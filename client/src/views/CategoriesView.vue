<script setup>
import { ref, onBeforeMount } from 'vue';
import Cookies from 'js-cookie';
import axios from 'axios';
import _ from 'lodash';

const categoryList = ref([]);
async function fetchCategories() {
    const r = await axios.get("/api/categories/");
    categoryList.value = r.data;
}

onBeforeMount(async () => {
    await fetchCategories();
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
})

const categoryToAdd = ref([]);
async function onCategoryAdd() {
    await axios.post("/api/categories/", {
        ...categoryToAdd.value
    });
    await fetchCategories();
}

async function onRemoveClick(category) {
    await axios.delete(`/api/categories/${category.id}/`);
    await fetchCategories();
}

const categoryToEdit = ref({});
async function onCategoryEdit(category) {
    categoryToEdit.value = { ...category };
}

async function onCategoryUpdate() {
    await axios.put(`/api/categories/${categoryToEdit.value.id}/`, {
        ...categoryToEdit.value
    });
    await fetchCategories();
}

</script>

<template>
    <div class="container-fluid p-2">
        <b>Список категорий:</b> <br>
        <div v-for="category in categoryList" class="category-item">
            <div>
                <b>{{ category.title }}</b> <br>
            </div>
            <div class="buttons">
                <button class="btn btn-primary m-1" @click="onCategoryEdit(category)" data-bs-toggle="modal"
                    data-bs-target="#editCategoryModal">
                    <i class="bi bi-pen-fill"></i>
                </button>
                <button class="btn btn-danger m-2" @click="onRemoveClick(category)">
                    <i class="bi bi-x"></i>
                </button>
            </div>
        </div>

        <b>Добавление категории</b> <br>
        <div class="container-fluid py-2 border rounded">
            <form @submit.prevent.stop="onCategoryAdd">
                <div class="row">
                    <div class="col">
                        <div class="form-floating">
                            <input type="text" placeholder="" class="form-control" v-model="categoryToAdd.title"
                                required />
                            <label>Название</label>
                        </div>
                    </div>
                    <div class="col-auto align-self-center">
                        <button class="btn btn-primary">
                            Добавить
                        </button>
                    </div>
                </div>
            </form>
        </div>

        <div class="modal fade" id="editCategoryModal">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <div class="modal-title fs-5">
                            Редактировать
                        </div>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        <div class="row">
                            <div class="col">
                                <div class="form-floating">
                                    <input type="text" class="form-control" placeholder="" required v-model="categoryToEdit.title" />
                                    <label>Название</label>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button class="btn btn-secondary">
                            Закрыть
                        </button>
                        <button class="btn btn-primary" @click="onCategoryUpdate" data-bs-dismiss="modal">
                            Сохранить
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.category-item {
    padding: 0.25rem 0.5rem;
    margin-bottom: 0.5rem;
    border: 1px solid silver;
    border-radius: 5px;
    display: grid;
    grid-template-columns: 2fr 1fr;
    align-items: center;
}

.buttons {
    justify-self: end;
}

.subtitle {
    font-size: small;
    font-weight: light;
    color: gray;
}
</style>