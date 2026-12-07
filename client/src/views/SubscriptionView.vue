<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import Cookies from 'js-cookie';
import axios from 'axios';
import _ from 'lodash';

const subscriptionList = ref([]);
async function fetchSubscriptions() {
    const r = await axios.get('/api/subscriptions/');
    subscriptionList.value = r.data;
}

const categoryList = ref([]);
async function fetchCategories() {
    const r = await axios.get("/api/categories/");
    categoryList.value = r.data;
}
const categoryListById = computed(() => {
    return _.keyBy(categoryList.value, x => x.id);
})

const subscriptionCatList = ref([]);
async function fetchSubscriptionCatList() {
    const r = await axios.get("/api/subscription-categories/");
    subscriptionCatList.value = _.groupBy(r.data, x => x.subscription);
}

onBeforeMount(async () => {
    await fetchSubscriptions();
    await fetchCategories();
    await fetchSubscriptionCatList();
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
})

const subscriptionToAdd = ref([]);
const selectCategoryIds = ref([]);
async function onCreateClick() {
    const subscription = await axios.post('/api/subscriptions/', {
        ...subscriptionToAdd.value
    })

    const requests = selectCategoryIds.value.map(cat => {
        return axios.post("/api/subscription-categories/", {
            subscription: subscription.data.id,
            category: cat
        })
    })

    await Promise.all(requests);
    await fetchSubscriptions();
    await fetchSubscriptionCatList();
}

async function onRemoveClick(subscription) {
    await axios.delete(`/api/subscriptions/${subscription.id}/`);
    await fetchSubscriptions();
}

const subscriptionToEdit = ref({});
const checkedCategories = ref([]);
const categoriesToEdit = ref([]);
async function onSubscriptionEdit(subscription) {
    subscriptionToEdit.value = { ...subscription };
    categoriesToEdit.value = subscriptionCatList.value[subscription.id];
    checkedCategories.value = categoriesToEdit.value.map(x => x.category);
}

async function onSubscriptionUpdate() {
    await axios.put(`/api/subscriptions/${subscriptionToEdit.value.id}/`, {
        ...subscriptionToEdit.value
    });

    const oldCatIds = categoriesToEdit.value.map(x => x.category);
    const newCatIds = checkedCategories.value;

    const idsToDelete = oldCatIds.filter(id => !newCatIds.includes(id));
    const idsToInsert = newCatIds.filter(id => !oldCatIds.includes(id));

    const deleteRequest = categoriesToEdit.value
        .filter(link => idsToDelete.includes(link.category))
        .map(link => {
            return axios.delete(`/api/subscription-categories/${link.id}/`)
        });

    const insertReqest = idsToInsert.map(catId => {
        return axios.post("/api/subscription-categories/", {
            subscription: subscriptionToEdit.value.id,
            category: catId
        })
    });

    await Promise.all([...deleteRequest, ...insertReqest]);
    await fetchSubscriptions();
    await fetchSubscriptionCatList();
}
</script>


<template>
    <div class="container-fluid p-2">
        {{ categ }}
        <div v-for="subscription in subscriptionList" class="subscription-item">
            <div>
                <b>{{ subscription.title }}</b> <br>
                <div class="subtitle">
                    <b>Стоимость:</b> {{ subscription.price }} ₽ <br>
                    <b>Длительность: </b> {{ subscription.duration }} дней <br>
                    <b>Категории: </b>
                    <div v-for="subscriptionCat in subscriptionCatList[subscription.id]">
                        {{ categoryListById[subscriptionCat.category].title }}
                    </div>
                </div>
            </div>
            <div class="buttons">
                <button class="btn btn-primary m-1" data-bs-toggle="modal" data-bs-target="#editSubscriptionModal"
                    @click="onSubscriptionEdit(subscription)">
                    <i class="bi bi-pen-fill"></i>
                </button>
                <button class="btn btn-danger m-2" @click="onRemoveClick(subscription)">
                    <i class="bi bi-x"></i>
                </button>
            </div>
        </div>

        <b>Добавление подписки</b> <br>
        <!-- обработчик отправки формы -->
        <form @submit.prevent.stop="onCreateClick">
            <div class="container-fluid py-2 border rounded">
                <div class="row">
                    <div class="col">
                        <div class="form-floating">
                            <input type="text" class="form-control" placeholder="" v-model="subscriptionToAdd.title"
                                required />
                            <label for="floatingInput">Название</label>
                        </div>
                    </div>
                    <div class="col-auto">
                        <div class="form-floating">
                            <input type="text" class="form-control" placeholder="" v-model="subscriptionToAdd.price"
                                required />
                            <label for="floatingInput">Стоимость</label>
                        </div>
                    </div>
                    <div class="col-auto">
                        <div class="form-floating">
                            <input type="text" class="form-control" placeholder="" v-model="subscriptionToAdd.duration"
                                required />
                            <label for="floatingInput">Период (дней)</label>
                        </div>
                    </div>
                </div>
                <div class="row mt-2">
                    <div class="col">
                        <div class="form-check">
                            <div v-for="category in categoryList" :key="category.id">
                                <input class="form-check-input" type="checkbox" :value="category.id"
                                    v-model="selectCategoryIds">
                                <label class="form-check-label">
                                    {{ category.title }}
                                </label>
                            </div>
                        </div>
                    </div>
                    <div class="col-auto align-self-end">
                        <button class="btn btn-primary">
                            Добавить
                        </button>
                    </div>
                </div>
            </div>
        </form>

        <div class="modal fade" id="editSubscriptionModal">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h1 class="modal-title fs-5" id="exampleModalLabel">
                            Редактировать
                        </h1>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body">
                        <div class="row">
                            <div class="col my-1">
                                <div class="form-floating">
                                    <input type="text" placeholder="" class="form-control"
                                        v-model="subscriptionToEdit.title" required />
                                    <label for="formFloating">Название</label>
                                </div>
                            </div>
                            <div class="col my-1">
                                <div class="form-floating">
                                    <input type="text" placeholder="" class="form-control"
                                        v-model="subscriptionToEdit.price" required />
                                    <label>Стоимость</label>
                                </div>
                            </div>
                        </div>
                        <div class="row">
                            <div class="col my-1">
                                <div class="form-floating">
                                    <input type="text" placeholder="" class="form-control"
                                        v-model="subscriptionToEdit.duration" required />
                                    <label>Период (дней)</label>
                                </div>
                            </div>
                            <div class="col">
                                <div class="form-check">
                                    <div v-for="category in categoryList" :key="category.id">
                                        <input class="form-check-input" type="checkbox" :value="category.id"
                                            v-model="checkedCategories">
                                        <label class="form-check-label">
                                            {{ category.title }}
                                        </label>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                            Закрыть
                        </button>
                        <button type="button" class="btn btn-primary" @click="onSubscriptionUpdate"
                            data-bs-dismiss="modal">
                            Сохранить
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped>
.subscription-item {
    padding: 0.25rem 0.5rem;
    margin-bottom: 0.5rem;
    border: 1px solid silver;
    border-radius: 5px;
    display: grid;
    grid-template-columns: 2fr 1fr;
    align-items: center;
}

.subtitle {
    font-size: small;
    font-weight: light;
    color: gray;
}


.buttons {
    justify-self: end;
}
</style>