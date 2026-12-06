<script setup>
import { ref, computed, onBeforeMount } from 'vue'
import Cookies from 'js-cookie';
import axios from 'axios';

const subscriptionList = ref([]);
async function fetchSubscriptions() {
    const r = await axios.get('/api/subscriptions/');
    subscriptionList.value = r.data;
    console.log(r.data)
}

onBeforeMount(async () => {
    fetchSubscriptions();
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
})

const subscriptionToAdd = ref([]);
async function onCreateClick() {
    await axios.post('/api/subscriptions/', {
        ...subscriptionToAdd.value
    })
    await fetchSubscriptions();
}

async function onRemoveClick(subscription) {
    await axios.delete(`/api/subscriptions/${subscription.id}/`);
    await fetchSubscriptions();
}
</script>

<template>
    <div class="container-fluid">
        <div v-for="item in subscriptionList" class="subscription-item">
            <div>
                <b>{{ item.title }}</b> <br>
                <div class="subtitle">
                    <b>Стоимость:</b> {{ item.price }} <br>
                    <b>Длительность: </b> {{ item.duration }} дней
                </div>
            </div>
            <div class="buttons">
                <button class="btn btn-primary m-1" data-bs-toggle="modal"
                    data-bs-target="#editMovieModal">
                    <i class="bi bi-pen-fill"></i>
                </button>
                <button class="btn btn-danger m-2" @click="onRemoveClick(item)">
                    <i class="bi bi-x"></i>
                </button>
            </div>
        </div>

        <b>Добавление подписки</b> <br>
        <!-- обработчик отправки формы -->
        <form @submit.prevent.stop="onCreateClick">
            <div class="row">
                <div class="col">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="subscriptionToAdd.title" required/>
                        <label for="floatingInput">Название</label>
                    </div>
                </div>
                <div class="col-auto">
                    <div class="form-floating">
                        <input type="text" class="form-control" v-model="subscriptionToAdd.price" required/>
                        <label for="floatingInput">Стоимость</label>
                    </div>
                </div>
                <div class="col-auto">
                    <button class="btn btn-primary">
                        Добавить
                    </button>
                </div>
            </div>
        </form>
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