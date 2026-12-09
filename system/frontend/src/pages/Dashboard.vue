<template>
	<div class="dashboard">
		<PageHeader
			title="Company Dashboard"
			subtitle="Business Development, Finance, Operations, and Technology at a glance."
		>
			<template #actions>
				<span v-if="data?.last_updated" class="last-updated">
					Last updated {{ formatAuditDateTime(data.last_updated) }}
				</span>
				<AppButton
					variant="outline"
					size="sm"
					:loading="dashboard.loading"
					@click="dashboard.reload()"
				>
					Refresh
				</AppButton>
			</template>
		</PageHeader>

		<div v-if="dashboard.loading && !data" class="metric-grid">
			<AppSkeleton v-for="n in 5" :key="n" variant="tile" />
		</div>

		<ErrorState
			v-else-if="dashboard.error && !data"
			title="Dashboard unavailable"
			message="Unable to load company metrics. Please try again."
			:on-retry="() => dashboard.reload()"
		/>

		<template v-else>
			<section v-for="department in departments" :key="department.key" class="department">
				<div class="department__header">
					<h2 class="department__title">{{ department.label }}</h2>
					<RouterLink
						v-if="department.route"
						:to="department.route"
						class="department__link"
					>
						View records
					</RouterLink>
				</div>
				<div class="metric-grid">
					<article
						v-for="metric in department.metrics"
						:key="metric.key"
						class="metric-card"
						:class="`metric-card--${metric.level}`"
					>
						<div class="metric-card__top">
							<span class="metric-card__label">{{ metric.label }}</span>
							<MetricIndicator :level="metric.level" :rule="metric.rule" />
						</div>
						<div class="metric-card__value">{{ formatMetric(metric) }}</div>
						<p class="metric-card__rule">{{ metric.rule }}</p>
					</article>
				</div>
			</section>

			<EmptyState
				v-if="!departments.length"
				title="No metrics yet"
				description="Metrics will appear once department records exist."
			/>
		</template>
	</div>
</template>

<script setup>
import { computed, onMounted, onUnmounted } from 'vue'
import { createResource } from 'frappe-ui'
import PageHeader from '@/components/ui/PageHeader.vue'
import AppButton from '@/components/ui/AppButton.vue'
import AppSkeleton from '@/components/ui/AppSkeleton.vue'
import EmptyState from '@/components/ui/EmptyState.vue'
import ErrorState from '@/components/ui/ErrorState.vue'
import MetricIndicator from '@/components/ui/MetricIndicator.vue'
import { formatAuditDateTime, formatCurrency } from '@/utils/format'

const dashboard = createResource({
	url: 'vision_system.shared.dashboard.company_dashboard',
	auto: true,
})

const data = computed(() => dashboard.data || null)
const departments = computed(() => data.value?.departments || [])

function formatMetric(metric) {
	const value = Number(metric.value || 0)
	if (metric.unit === 'currency') return formatCurrency(value)
	if (metric.unit === 'percent') return `${value.toFixed(1)}%`
	if (metric.unit === 'days') return `${Math.round(value)} days`
	return value.toLocaleString('en-PH')
}

let refreshTimer
function refresh() {
	dashboard.reload()
}
function refreshWhenVisible() {
	if (document.visibilityState === 'visible') refresh()
}

onMounted(() => {
	refreshTimer = window.setInterval(refresh, 60000)
	window.addEventListener('focus', refresh)
	document.addEventListener('visibilitychange', refreshWhenVisible)
})

onUnmounted(() => {
	window.clearInterval(refreshTimer)
	window.removeEventListener('focus', refresh)
	document.removeEventListener('visibilitychange', refreshWhenVisible)
})
</script>

<style scoped>
.dashboard {
	background: var(--color-gray-50);
	min-height: 100vh;
	padding: var(--page-pad);
	color: var(--color-gray-900);
}
.last-updated {
	color: var(--color-gray-600);
	font-size: var(--fs-xs);
}
.department {
	margin-bottom: var(--space-6);
}
.department__header {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: var(--space-3);
	margin-bottom: var(--space-3);
}
.department__title {
	margin: 0;
	font-size: var(--fs-md);
	font-weight: 600;
}
.department__link {
	color: var(--color-blue-700);
	font-size: var(--fs-sm);
	font-weight: 500;
	text-decoration: none;
}
.department__link:hover {
	text-decoration: underline;
}
.metric-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
	gap: var(--space-3);
}
.metric-card {
	background: var(--color-white);
	border: 1px solid var(--color-gray-200);
	border-left-width: 4px;
	border-radius: var(--radius-lg);
	box-shadow: var(--shadow-xs);
	padding: var(--space-4) var(--space-5);
	min-width: 0;
}
.metric-card--green {
	border-left-color: var(--color-emerald-600);
}
.metric-card--amber {
	border-left-color: var(--color-amber-500);
}
.metric-card--red {
	border-left-color: var(--color-red-600);
}
.metric-card__top {
	display: flex;
	align-items: flex-start;
	justify-content: space-between;
	gap: var(--space-2);
}
.metric-card__label {
	color: var(--color-gray-600);
	font-size: var(--fs-xs);
	font-weight: 600;
	letter-spacing: 0.03em;
	text-transform: uppercase;
}
.metric-card__value {
	margin-top: var(--space-2);
	font-size: var(--fs-xl);
	font-weight: 700;
	font-variant-numeric: tabular-nums;
	overflow-wrap: anywhere;
}
.metric-card__rule {
	margin: var(--space-2) 0 0;
	color: var(--color-gray-500);
	font-size: var(--fs-xs);
}
@media (max-width: 640px) {
	.metric-grid {
		grid-template-columns: 1fr;
	}
}
</style>
