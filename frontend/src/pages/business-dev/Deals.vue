<script setup>
import { ref, computed } from 'vue'
import { createListResource } from 'frappe-ui'
import AddDealDialog from '@/pages/business-dev/AddDealDialog.vue'
import DealDetailDialog from '@/pages/business-dev/DealDetailDialog.vue'
import { useToast } from '@/composables/useToast'
import { session } from '@/data/session'
import { displayValue, formatCurrency, formatDateTime } from '@/utils/format'
import { useListControls } from '@/utils/useListControls'
import PageHeader from '@/components/ui/PageHeader.vue'
import AppSkeleton from '@/components/ui/AppSkeleton.vue'
import AppSearchInput from '@/components/ui/AppSearchInput.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import ErrorState from '@/components/ui/ErrorState.vue'
import StatusBadge from '@/components/ui/StatusBadge.vue'
import ListControlsBar from '@/components/ui/ListControlsBar.vue'
import PlusIcon from '~icons/lucide/plus'
import SearchIcon from '~icons/lucide/search'

const { showToast } = useToast()
const canWrite = computed(() => session.canWrite('Deal'))

const dealsResource = createListResource({
	doctype: 'Deal',
	fields: ['name', 'deal_title', 'client', 'stage', 'value', 'expected_close_date', 'creation'],
	orderBy: 'modified desc',
	pageLength: 200,
	auto: true,
})

const stagesResource = createListResource({
	doctype: 'Pipeline Stage',
	fields: ['name', 'stage_name', 'sequence'],
	orderBy: 'sequence asc',
	pageLength: 100,
	auto: true,
})

const firstStage = computed(() => stagesResource.data?.[0]?.stage_name || '')
const deals = computed(() => dealsResource.data || [])
const stageOptions = computed(() => {
	const values = [...new Set(deals.value.map((d) => d.stage).filter(Boolean))].sort((a,b)=>a.localeCompare(b))
	return [{ label: 'All stages', value: '' }, ...values.map((v) => ({ label: v, value: v }))]
})
const sortOptions = [
	{ label: 'Modified (newest)', value: 'creation|desc' },
	{ label: 'Title (A-Z)', value: 'deal_title|asc' },
	{ label: 'Title (Z-A)', value: 'deal_title|desc' },
	{ label: 'Value (high-low)', value: 'value|desc' },
	{ label: 'Value (low-high)', value: 'value|asc' },
	{ label: 'Expected close (soonest)', value: 'expected_close_date|asc' },
]
const list = useListControls(deals, {
	searchFields: (d) => [d.deal_title, d.client, d.stage],
	filterDefs: [{ key: 'stage', getValue: (d) => d.stage }],
	initialSortKey: 'creation',
	initialSortDir: 'desc',
	initialPageSize: 10,
	getSortValue: (row, key) => {
		if (key === 'value') return Number(row?.value || 0)
		return row?.[key]
	},
})
const sortValue = computed({
	get: () => list.sortKey.value + '|' + list.sortDir.value,
	set: (value) => {
		const [key, dir] = String(value).split('|')
		list.sortKey.value = key
		list.sortDir.value = dir || 'asc'
	},
})

const showDealDialog = ref(false)
const showDealDetail = ref(false)
const selectedDealName = ref('')

function openAdd() {
	showDealDialog.value = true
}

function openDetail(deal) {
	selectedDealName.value = deal.name
	showDealDetail.value = true
}

function onCreated() {
	dealsResource.reload()
	showToast('Deal Saved')
}

function onUpdated() {
	dealsResource.reload()
}

function onDeleted() {
	dealsResource.reload()
	showToast('Deal Deleted')
}
</script>

<template>
	<div class="deals-page">
		<PageHeader title="Business Development · Deals">
			<template v-if="canWrite" #actions>
				<button class="btn-secondary" :disabled="!firstStage" @click="openAdd">
					<PlusIcon class="btn-icon" aria-hidden="true" />
					Add Deal
				</button>
			</template>
		</PageHeader>

		<div class="page-toolbar">
			<AppSearchInput
				v-model="list.search.value"
				class="page-search"
				label="Search deals"
				placeholder="Search by title, client, or stage..."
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
					<span>Stage</span>
					<select v-model="list.filters.value.stage" class="inline-filter__select" aria-label="Filter by stage">
						<option v-for="opt in stageOptions" :key="opt.value || 'all'" :value="opt.value">{{ opt.label }}</option>
					</select>
				</label>
			</template>
		</ListControlsBar>

		<div class="table-wrap">
			<AppSkeleton
				v-if="dealsResource.loading && !dealsResource.data"
				variant="table"
				:rows="6"
				:cols="6"
			/>
			<ErrorState
				v-else-if="dealsResource.error && !dealsResource.data"
				title="Couldn't load deals"
				:message="dealsResource.error?.messages?.[0] || dealsResource.error?.message || ''"
				:on-retry="() => dealsResource.reload()"
			/>
			<EmptyState
				v-else-if="!dealsResource.data?.length"
				title="No deals yet"
				:description="
					canWrite
						? 'Add your first deal to start tracking your sales pipeline.'
						: 'Deals will appear here once the Business Development team adds them.'
				"
			>
				<template v-if="canWrite" #action>
					<button class="btn-secondary" :disabled="!firstStage" @click="openAdd">
						<PlusIcon class="btn-icon" aria-hidden="true" />
						Add Deal
					</button>
				</template>
			</EmptyState>
			<EmptyState
				v-else-if="list.total.value === 0"
				:icon="SearchIcon"
				title="No records found."
				description="Try a different search or filter, or clear them to see all deals."
			>
				<template #action>
					<button class="btn-secondary" @click="list.clearFilters()">Clear</button>
				</template>
			</EmptyState>
			<div v-else class="table-scroll">
				<table class="deals-table">
					<thead>
						<tr>
							<th>Deal Title</th>
							<th>Client</th>
							<th>Stage</th>
							<th>Value</th>
							<th>Expected Close</th>
							<th>Created</th>
						</tr>
					</thead>
					<tbody>
						<tr
							v-for="d in list.paged.value"
							:key="d.name"
							class="clickable-row"
							@click="openDetail(d)"
						>
							<td class="strong">{{ d.deal_title }}</td>
							<td>{{ displayValue(d.client) }}</td>
							<td>
								<StatusBadge :value="d.stage" />
							</td>
							<td>{{ formatCurrency(d.value) }}</td>
							<td>{{ displayValue(d.expected_close_date) }}</td>
							<td>{{ formatDateTime(d.creation) }}</td>
						</tr>
					</tbody>
				</table>
			</div>
		</div>

		<AddDealDialog v-model="showDealDialog" :stage="firstStage" @created="onCreated" />
		<DealDetailDialog
			v-model="showDealDetail"
			:deal-name="selectedDealName"
			@updated="onUpdated"
			@deleted="onDeleted"
		/>
	</div>
</template>

<style scoped>
.deals-page {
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
.table-wrap {
	background: var(--color-white);
	border: 1px solid var(--color-gray-200);
	border-radius: var(--radius-md);
	overflow: hidden;
}
.table-scroll {
	overflow-x: auto;
}
.deals-table {
	width: 100%;
	border-collapse: collapse;
}
.deals-table th,
.deals-table td {
	text-align: left;
	padding: var(--space-3) var(--space-4);
	font-size: var(--fs-sm);
	border-bottom: 1px solid var(--color-gray-200);
	white-space: nowrap;
}
.deals-table th {
	color: var(--color-gray-600);
	font-weight: 600;
	font-size: var(--fs-xs);
	text-transform: uppercase;
	background: var(--color-gray-50);
}
.deals-table tr:last-child td {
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
</style>
