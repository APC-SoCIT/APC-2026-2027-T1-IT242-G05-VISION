<template>
	<Dialog v-model="show" :options="{ title: dialogTitle }">
		<template #body-content>
			<div class="form-grid">
				<AppButton variant="ghost" size="sm" @click="showImport = true">
					Import from Data
				</AppButton>
				<ImportDialog
					v-model="showImport"
					kind="product"
					@imported="applyImport"
					@unavailable="onImportUnavailable"
				/>
				<AppTextInput
					v-model="form.product_name"
					label="Product Name"
					required
					placeholder="e.g. Clinic Software License"
				/>
				<AppSelect
					v-model="form.type"
					label="Type"
					required
					:options="typeOptions"
					placeholder="Select type"
				/>
				<AppTextInput v-model="form.description" label="Description" type="text" />
				<AppTextInput
					v-model.number="form.price"
					label="Price"
					type="number"
					min="0"
					step="0.01"
				/>
				<div v-if="errorText" class="error-msg">
					<AlertCircleIcon class="btn-icon" aria-hidden="true" />
					{{ errorText }}
				</div>
			</div>
		</template>
		<template #actions>
			<AppButton
				variant="solid"
				theme="gray"
				:disabled="!form.product_name || !form.type || isLoading"
				:loading="isLoading"
				@click="submit"
			>
				{{ isEdit ? 'Save Changes' : 'Save Product' }}
			</AppButton>
		</template>
	</Dialog>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { Dialog, createResource, call } from 'frappe-ui'
import AlertCircleIcon from '~icons/lucide/alert-circle'
import AppTextInput from '@/components/ui/AppTextInput.vue'
import AppSelect from '@/components/ui/AppSelect.vue'
import AppButton from '@/components/ui/AppButton.vue'
import ImportDialog from '@/components/ui/ImportDialog.vue'

const props = defineProps({
	modelValue: Boolean,
	editName: { type: String, default: null },
})
const emit = defineEmits(['update:modelValue', 'created', 'updated'])

const show = ref(props.modelValue)
const showImport = ref(false)
const importError = ref('')
watch(
	() => props.modelValue,
	(v) => (show.value = v)
)

const isEdit = computed(() => !!props.editName)
const dialogTitle = computed(() => (isEdit.value ? 'Edit Product' : 'Add Product'))

const form = reactive({
	product_name: '',
	type: '',
	description: '',
	price: 0,
})

const typeOptions = [
	{ label: 'Software', value: 'Software' },
	{ label: 'Hardware', value: 'Hardware' },
	{ label: 'Consulting', value: 'Consulting' },
	{ label: 'Support', value: 'Support' },
]

const loading = ref(false)
const loaded = ref(null)
const loadError = ref(null)

const createProduct = createResource({
	url: 'frappe.client.insert',
	method: 'POST',
})
const saveProduct = createResource({
	url: 'frappe.client.save',
	method: 'POST',
})
const activeResource = computed(() => (isEdit.value ? saveProduct : createProduct))
const isLoading = computed(() => loading.value || !!activeResource.value.loading)
const errorText = computed(() => {
	const err = importError.value
		? { message: importError.value }
		: activeResource.value.error || loadError.value
	if (!err) return ''
	const message = err.messages?.[0] || err.message || 'Something went wrong'
	return String(message).replace(/<[^>]+>/g, '')
})

function resetForm() {
	Object.keys(form).forEach((k) => (form[k] = ''))
	form.price = 0
	importError.value = ''
}

async function prepare() {
	resetForm()
	loaded.value = null
	loadError.value = null
	createProduct.reset()
	saveProduct.reset()
	if (!props.editName) return

	loading.value = true
	try {
		const doc = await call('frappe.client.get', {
			doctype: 'Product',
			name: props.editName,
		})
		loaded.value = doc
		form.product_name = doc.product_name || ''
		form.type = doc.type || ''
		form.description = doc.description || ''
		form.price = Number(doc.price) || 0
	} catch (e) {
		loadError.value = e
	} finally {
		loading.value = false
	}
}

watch(show, (v) => {
	emit('update:modelValue', v)
	if (v) prepare()
})

function applyImport(values) {
	importError.value = ''
	if (values.product_name !== undefined) form.product_name = values.product_name
	if (values.description !== undefined) form.description = values.description
	if (values.type !== undefined && typeOptions.some((option) => option.value === values.type)) {
		form.type = values.type
	}
	if (values.price !== undefined) form.price = Number(values.price) || 0
}

function onImportUnavailable() {
	importError.value = 'Import unavailable. Please enter the details manually.'
}

function submit() {
	if (!form.product_name || !form.type || isLoading.value) return
	const payload = { ...form, price: Number(form.price) || 0 }
	const doc = isEdit.value ? { ...loaded.value, ...payload } : { doctype: 'Product', ...payload }
	activeResource.value.submit(
		{ doc },
		{
			onSuccess: (saved) => {
				emit(isEdit.value ? 'updated' : 'created', saved)
				show.value = false
			},
		}
	)
}
</script>

<style scoped>
.form-grid {
	display: flex;
	flex-direction: column;
	gap: var(--space-3);
}
.error-msg {
	display: flex;
	align-items: center;
	gap: var(--space-1);
	color: var(--color-red-600);
	font-size: var(--fs-sm);
}
.btn-icon {
	width: 14px;
	height: 14px;
	flex-shrink: 0;
}
</style>
