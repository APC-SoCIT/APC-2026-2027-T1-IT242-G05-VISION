import { computed, ref, watch } from 'vue'

export function useListControls(items, options = {}) {
	const search = ref('')
	const filters = ref({ ...(options.initialFilters || {}) })
	const sortKey = ref(options.initialSortKey || '')
	const sortDir = ref(options.initialSortDir || 'asc')
	const page = ref(1)
	const pageSize = ref(options.initialPageSize || 10)

	const pageSizeOptions = options.pageSizeOptions || [10, 20, 50]

	function normalize(v) {
		return String(v ?? '').toLowerCase()
	}

	function getValue(row, key) {
		if (typeof options.getSortValue === 'function') {
			const custom = options.getSortValue(row, key)
			if (custom !== undefined) return custom
		}
		return row?.[key]
	}

	const searched = computed(() => {
		const list = items.value || []
		const q = search.value.trim().toLowerCase()
		const filterDefs = options.filterDefs || []
		return list.filter((row) => {
			for (const def of filterDefs) {
				const selected = filters.value[def.key]
				if (!selected) continue
				const rowValue =
					typeof def.getValue === 'function' ? def.getValue(row) : row?.[def.key]
				if (String(rowValue ?? '') !== String(selected)) return false
			}
			if (!q) return true
			const fields =
				typeof options.searchFields === 'function'
					? options.searchFields(row)
					: options.searchFields || []
			return fields.some((field) => normalize(field).includes(q))
		})
	})

	const sorted = computed(() => {
		const list = [...searched.value]
		const key = sortKey.value
		if (!key) return list
		const dir = sortDir.value === 'desc' ? -1 : 1
		return list.sort((a, b) => {
			const av = getValue(a, key)
			const bv = getValue(b, key)
			if (av == null && bv == null) return 0
			if (av == null) return 1
			if (bv == null) return -1
			if (typeof av === 'number' && typeof bv === 'number') return (av - bv) * dir
			const an = Number(av)
			const bn = Number(bv)
			const aNum = !Number.isNaN(an) && String(av).trim() !== '' && typeof av !== 'boolean'
			const bNum = !Number.isNaN(bn) && String(bv).trim() !== '' && typeof bv !== 'boolean'
			if (aNum && bNum) return (an - bn) * dir
			return String(av).localeCompare(String(bv), undefined, { numeric: true, sensitivity: 'base' }) * dir
		})
	})

	const total = computed(() => sorted.value.length)
	const totalPages = computed(() => Math.max(1, Math.ceil(total.value / pageSize.value)))

	const paged = computed(() => {
		const start = (page.value - 1) * pageSize.value
		return sorted.value.slice(start, start + pageSize.value)
	})

	function setSort(key) {
		if (sortKey.value === key) {
			sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc'
		} else {
			sortKey.value = key
			sortDir.value = 'asc'
		}
	}

	function clearFilters() {
		search.value = ''
		for (const key of Object.keys(filters.value)) filters.value[key] = ''
		page.value = 1
	}

	const hasActiveFilters = computed(() => {
		if (search.value.trim()) return true
		return Object.values(filters.value).some((v) => String(v ?? '').trim() !== '')
	})

	watch([search, filters, pageSize], () => {
		page.value = 1
	}, { deep: true })

	watch(totalPages, (max) => {
		if (page.value > max) page.value = max
	})

	return {
		search,
		filters,
		sortKey,
		sortDir,
		page,
		pageSize,
		pageSizeOptions,
		searched,
		sorted,
		paged,
		total,
		totalPages,
		hasActiveFilters,
		setSort,
		clearFilters,
	}
}
