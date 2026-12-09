<script setup>
import { ref, computed } from 'vue'
import { createListResource, call } from 'frappe-ui'
import ProductFormDialog from '@/pages/business-dev/ProductFormDialog.vue'
import { useToast } from '@/composables/useToast'
import { session } from '@/data/session'
import { displayValue, formatDateTime } from '@/utils/format'
import { useListControls } from '@/utils/useListControls'
import PageHeader from '@/components/ui/PageHeader.vue'
import AppSkeleton from '@/components/ui/AppSkeleton.vue'
import AppSearchInput from '@/components/ui/AppSearchInput.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import ErrorState from '@/components/ui/ErrorState.vue'
import AppConfirmDialog from '@/components/ui/AppConfirmDialog.vue'
import DashboardRecordDetailDialog from '@/components/ui/DashboardRecordDetailDialog.vue'
import ListControlsBar from '@/components/ui/ListControlsBar.vue'
import PlusIcon from '~icons/lucide/plus'
import SearchIcon from '~icons/lucide/search'

const { showToast } = useToast()
const canWrite = computed(() => session.canWrite('Product'))
const showProductDialog = ref(false)
const editName = ref(null)

const productsResource = createListResource({
	doctype: 'Product',
	fields: ['name', 'product_name', 'type', 'description', 'creation'],
	orderBy: 'product_name asc',
	pageLength: 200,
	auto: true,
})

const products = computed(() => productsResource.data || [])
const typeOptions = computed(() => {
	const values = [...new Set(products.value.map((p) => p.type).filter(Boolean))].sort((a,b)=>a.localeCompare(b))
	return [{ label: 'All types', value: '' }, ...values.map((v) => ({ label: v, value: v }))]
})
const sortOptions = [
	{ label: 'Name (A-Z)', value: 'product_name|asc' },
	{ label: 'Name (Z-A)', value: 'product_name|desc' },
	{ label: 'Type (A-Z)', value: 'type|asc' },
	{ label: 'Created (newest)', value: 'creation|desc' },
	{ label: 'Created (oldest)', value: 'creation|asc' },
]
const list = useListControls(products, {
	searchFields: (p) => [p.product_name, p.type, p.description],
	filterDefs: [{ key: 'type', getValue: (p) => p.type }],
	initialSortKey: 'product_name',
	initialSortDir: 'asc',
	initialPageSize: 10,
})
const sortValue = computed({
	get: () => list.sortKey.value + '|' + list.sortDir.value,
	set: (value) => {
		const [key, dir] = String(value).split('|')
		list.sortKey.value = key
		list.sortDir.value = dir || 'asc'
	},
})

function onProductCreated(doc) {
	productsResource.reload()
	showToast('Product Saved')
}

function onProductUpdated(doc) {
	productsResource.reload()
	showToast('Product Updated')
}

function openCreate() {
	editName.value = null
	showProductDialog.value = true
}

function openEdit(product) {
	editName.value = product.name
	showProductDialog.value = true
}

const showDetail = ref(false)
const detailRecord = ref(null)

function openDetail(product) {
	detailRecord.value = { doctype: 'Product', name: product.name }
	showDetail.value = true
}

const showConfirm = ref(false)
const pendingDelete = ref(null)
const deleting = ref(false)
const deleteError = ref('')

function askDelete(product) {
	pendingDelete.value = product
	deleteError.value = ''
	showConfirm.value = true
}

async function doDelete() {
	if (!pendingDelete.value) return
	deleting.value = true
	try {
		await call('frappe.client.delete', {
			doctype: 'Product',
			name: pendingDelete.value.name,
		})
		showConfirm.value = false
		deleteError.value = ''
		productsResource.reload()
		showToast('Product Deleted')
	} catch (e) {
		deleteError.value = String(
			e?.messages?.[0] || e?.message || 'Could not delete product.'
		).replace(/<[^>]+>/g, '')
		showConfirm.value = false
	} finally {
		deleting.value = false
		pendingDelete.value = null
	}
}


</script>

<template>
	<div class="products-page">
		<PageHeader title="Business Development · Products">
			<template v-if="canWrite" #actions>
				<button class="btn-secondary" @click="openCreate">
					<PlusIcon class="btn-icon" aria-hidden="true" />
					Add Product
				</button>
			</template>
		</PageHeader>

		<div class="page-toolbar">
			<AppSearchInput
				v-model="list.search.value"
				class="page-search"
				label="Search products"
				placeholder="Search by name or type..."
			/>
		</div>
		<ListControlsBar
			:sort-value="sortValue"
			:sort-options="sortOptions"
			:page-size="list.pageSize.value"
			:page-size-options="list.pageSizeOptions"
			:page="list.page.value"
			:total-pages="list.totalPages.value"
			:total="list.total.value"
			:has-active-filters="list.hasActiveFilters.value"
			@update:sort-value="sortValue = $event"
			@update:page-size="list.pageSize.value = $event"
			@update:page="list.page.value = $event"
			@clear="list.clearFilters()"
		>
			<template #filters>
				<label class="inline-filter">
					<span>Type</span>
					<select v-model="list.filters.value.type" class="inline-filter__select" aria-label="Filter by type">
						<option v-for="opt in typeOptions" :key="opt.value || 'all'" :value="opt.value">{{ opt.label }}</option>
					</select>
				</label>
			</template>
		</ListControlsBar>

		<div v-if="deleteError" class="delete-error" role="alert">{{ deleteError }}</div>

		<div class="table-wrap">
			<AppSkeleton
				v-if="productsResource.loading && !productsResource.data"
				variant="table"
				:rows="6"
				:cols="4"
			/>
			<ErrorState
				v-else-if="productsResource.error && !productsResource.data"
				title="Couldn't load products"
				:message="
					productsResource.error?.messages?.[0] || productsResource.error?.message || ''
				"
				:on-retry="() => productsResource.reload()"
			/>
			<EmptyState
				v-else-if="!productsResource.data?.length"
				title="No products yet"
				:description="
					canWrite
						? 'Add your first product so deals can reference it in line items.'
						: 'Products will appear here once the Business Development team adds them.'
				"
			>
				<template v-if="canWrite" #action>
					<button class="btn-secondary" @click="openCreate">
						<PlusIcon class="btn-icon" aria-hidden="true" />
						Add Product
					</button>
				</template>
			</EmptyState>
			<EmptyState
				v-else-if="list.total.value === 0"
				:icon="SearchIcon"
				title="No records found."
				description="Try a different search or filter, or clear them to see all products."
			>
				<template #action>
					<button class="btn-secondary" @click="list.clearFilters()">Clear</button>
				</template>
			</EmptyState>
			<div v-else class="table-scroll">
				<table class="products-table">
					<thead>
						<tr>
							<th>Product Name</th>
							<th>Type</th>
							<th>Description</th>
							<th>Created</th>
							<th v-if="canWrite"><span class="sr-only">Actions</span></th>
						</tr>
					</thead>
					<tbody>
						<tr
							v-for="p in list.paged.value"
							:key="p.name"
							class="clickable-row"
							@click="openDetail(p)"
						>
							<td class="strong">{{ p.product_name }}</td>
							<td>
								<span class="type-badge">{{ displayValue(p.type) }}</span>
							</td>
							<td class="description-cell">{{ displayValue(p.description) }}</td>
							<td>{{ formatDateTime(p.creation) }}</td>
							<td v-if="canWrite" class="actions" @click.stop>
								<button class="btn-secondary" @click="openEdit(p)">Edit</button>
								<button class="btn-secondary btn-danger" @click="askDelete(p)">
									Delete
								</button>
							</td>
						</tr>
					</tbody>
				</table>
			</div>
		</div>

		<ProductFormDialog
			v-model="showProductDialog"
			:edit-name="editName"
			@created="onProductCreated"
			@updated="onProductUpdated"
		/>
		<AppConfirmDialog
			v-model="showConfirm"
			title="Delete Product"
			:message="
				pendingDelete
					? 'Delete product ' +
					  (pendingDelete.product_name || pendingDelete.name) +
					  '? This cannot be undone.'
					: ''
			"
			confirm-label="Delete"
			destructive
			:loading="deleting"
			@confirm="doDelete"
			@cancel="pendingDelete = null"
		/>
		<DashboardRecordDetailDialog v-model="showDetail" :record="detailRecord" />
	</div>
</template>

<style scoped>
.products-page {
	background: var(--color-gray-50);
	min-height: 100vh;
	padding: var(--page-pad);
	color: var(--color-gray-900);
}
.btn-icon {
	width: 14px;
	height: 14px;
	flex-shrink: 0;
}
.page-toolbar { margin-bottom: var(--space-3); }
.page-search { max-width: 360px; }
.inline-filter { display: flex; flex-direction: column; gap: 4px; font-size: var(--fs-xs); color: var(--color-gray-600); font-weight: 500; }
.inline-filter__select { border: 1px solid var(--color-gray-200); border-radius: var(--radius-md); padding: 6px 10px; font-size: var(--fs-sm); background: var(--color-white); color: var(--color-gray-900); min-width: 180px; }
.delete-error {
	display: flex;
	align-items: center;
	gap: var(--space-2);
	background: var(--color-red-50);
	border: 1px solid var(--color-red-200);
	color: var(--color-red-700);
	border-radius: var(--radius-md);
	padding: var(--space-2) var(--space-3);
	font-size: var(--fs-sm);
	margin-bottom: var(--space-4);
}
.btn-danger {
	color: var(--color-red-600);
}
.search-icon {
	position: absolute;
	left: var(--space-3);
	top: 50%;
	transform: translateY(-50%);
	width: 16px;
	height: 16px;
	color: var(--color-gray-500);
	pointer-events: none;
}
.search-input {
	width: 100%;
	max-width: 360px;
	border: 1px solid var(--color-gray-200);
	border-radius: var(--radius-md);
	padding: var(--space-2) var(--space-3) var(--space-2) 36px;
	font-size: var(--fs-sm);
	margin-bottom: var(--space-4);
	background: var(--color-white);
	font-family: inherit;
	color: var(--color-gray-900);
	box-sizing: border-box;
}
.table-wrap {
	background: var(--color-white);
	border: 1px solid var(--color-gray-200);
	border-radius: var(--radius-md);
	overflow: hidden;
}
.table-scroll {
	overflow-x: auto;
}
.products-table {
	width: 100%;
	border-collapse: collapse;
}
.products-table th,
.products-table td {
	text-align: left;
	padding: var(--space-3) var(--space-4);
	font-size: var(--fs-sm);
	border-bottom: 1px solid var(--color-gray-200);
}
.products-table th {
	color: var(--color-gray-600);
	font-weight: 600;
	font-size: var(--fs-xs);
	text-transform: uppercase;
	background: var(--color-gray-50);
	white-space: nowrap;
}
.products-table tr:last-child td {
	border-bottom: none;
}
.strong {
	font-weight: 600;
}
.clickable-row {
	cursor: pointer;
}
.clickable-row:hover {
	background: var(--color-gray-50);
}
.actions {
	white-space: nowrap;
	text-align: right;
}
.actions button + button {
	margin-left: var(--space-2);
}
.sr-only {
	position: absolute;
	width: 1px;
	height: 1px;
	padding: 0;
	margin: -1px;
	overflow: hidden;
	clip: rect(0, 0, 0, 0);
	white-space: nowrap;
	border: 0;
}
.description-cell {
	min-width: 260px;
}
.type-badge {
	display: inline-block;
	background: var(--color-amber-100);
	color: var(--color-amber-700);
	padding: 2px var(--space-2);
	border-radius: var(--radius-full);
	font-size: var(--fs-xs);
	font-weight: 600;
	white-space: nowrap;
}
@media (max-width: 640px) {
	.search-input {
		max-width: none;
	}
}
</style>
