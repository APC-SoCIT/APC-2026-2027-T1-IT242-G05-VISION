<template>
	<div class="list-controls">
		<div class="list-controls__left">
			<slot name="filters" />
			<AppButton v-if="hasActiveFilters" variant="ghost" size="sm" @click="$emit('clear')">Clear</AppButton>
		</div>
		<div class="list-controls__right">
			<label class="list-controls__label">
				<span>Sort</span>
				<select class="list-controls__select" :value="sortValue" @change="$emit('update:sortValue', $event.target.value)">
					<option v-for="opt in sortOptions" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
				</select>
			</label>
			<label class="list-controls__label">
				<span>Rows</span>
				<select class="list-controls__select" :value="pageSize" @change="$emit('update:pageSize', Number($event.target.value))">
					<option v-for="n in pageSizeOptions" :key="n" :value="n">{{ n }}</option>
				</select>
			</label>
		</div>
	</div>
	<div class="list-meta">
		<span>
			{{ total }} {{ total === 1 ? 'record' : 'records' }}
			<small>From the first 200 loaded records.</small>
		</span>
		<div v-if="totalPages > 1" class="pager">
			<AppButton variant="outline" size="sm" :disabled="page <= 1" @click="$emit('update:page', page - 1)">Prev</AppButton>
			<span class="pager__text">Page {{ page }} of {{ totalPages }}</span>
			<AppButton variant="outline" size="sm" :disabled="page >= totalPages" @click="$emit('update:page', page + 1)">Next</AppButton>
		</div>
	</div>
</template>

<script setup>
import AppButton from '@/components/ui/AppButton.vue'

defineProps({
	sortValue: { type: String, default: '' },
	sortOptions: { type: Array, default: () => [] },
	pageSize: { type: Number, default: 10 },
	pageSizeOptions: { type: Array, default: () => [10, 20, 50] },
	page: { type: Number, default: 1 },
	totalPages: { type: Number, default: 1 },
	total: { type: Number, default: 0 },
	hasActiveFilters: { type: Boolean, default: false },
})
defineEmits(['update:sortValue', 'update:pageSize', 'update:page', 'clear'])
</script>

<style scoped>
.list-controls {
	display: flex;
	justify-content: space-between;
	align-items: flex-end;
	gap: var(--space-3);
	flex-wrap: wrap;
	margin-bottom: var(--space-3);
}
.list-controls__left,
.list-controls__right {
	display: flex;
	align-items: flex-end;
	gap: var(--space-3);
	flex-wrap: wrap;
}
.list-controls__label {
	display: flex;
	flex-direction: column;
	gap: 4px;
	font-size: var(--fs-xs);
	color: var(--color-gray-600);
	font-weight: 500;
}
.list-controls__select {
	border: 1px solid var(--color-gray-200);
	border-radius: var(--radius-md);
	padding: 6px 10px;
	font-size: var(--fs-sm);
	background: var(--color-white);
	color: var(--color-gray-900);
	min-width: 140px;
}
.list-meta {
	display: flex;
	justify-content: space-between;
	align-items: center;
	gap: var(--space-3);
	margin-bottom: var(--space-3);
	font-size: var(--fs-sm);
	color: var(--color-gray-600);
	flex-wrap: wrap;
}
.list-meta small {
	display: block;
	font-size: var(--fs-xs);
	color: var(--color-gray-500);
}
.pager {
	display: flex;
	align-items: center;
	gap: var(--space-2);
}
.pager__text {
	font-size: var(--fs-xs);
	color: var(--color-gray-600);
	min-width: 90px;
	text-align: center;
}
</style>
