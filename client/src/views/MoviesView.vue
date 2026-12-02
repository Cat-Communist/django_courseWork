<script setup>
import { computed, ref, onBeforeMount } from 'vue'
import axios from 'axios'
import Cookies from 'js-cookie'

const movieList = ref([]);
const categoryList = ref([])
async function fetchMovies() {
    const r = await axios.get("/api/movies/");
    // console.log(r.data);
    movieList.value = r.data;
}

async function fetchCategories() {
    const r = await axios.get("/api/categories/");
    categoryList.value = r.data;
    console.log(r.data)
}

onBeforeMount(async () => {
    await fetchMovies();
    await fetchCategories();
    axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
})

const movieToAdd = ref([]);
async function onMovieToAdd() {
    await axios.post("/api/movies/", {
        ...movieToAdd.value,
    });
    await fetchMovies();
}

async function onRemoveClick(movie) {
    await axios.delete(`/api/movies/${movie.id}/`);
    await fetchMovies();
}

const movieToEdit = ref([]);
async function onMovieEditClick(movie) {
    movieToEdit.value = { ...movie };
}

async function onUpdateMovie() {
    await axios.put(`/api/movies/${movieToEdit.value.id}/`, {
        ...movieToEdit.value
    });
    await fetchMovies();
}

</script>

<template>
    <div class="container-fluid">
        <div class="p-2">
            <h3>Работа с бэкендом</h3>

            <b>Список фильмов:</b> <br>
            <div v-for="item in movieList" class="movie-item">
                <div>
                    <b>{{ item.title }}</b> <br>
                    <div class="subtitle">
                        <b>Описание:</b> {{ item.description }} <br>
                        <b>Длительность: </b> {{ item.duration }}
                    </div>
                </div>
                <div class="buttons">
                    <button class="btn btn-primary m-1" @click="onMovieEditClick(item)" data-bs-toggle="modal"
                        data-bs-target="#editMovieModal">
                        <i class="bi bi-pen-fill"></i>
                    </button>
                    <button class="btn btn-danger m-2" @click="onRemoveClick(item)">
                        <i class="bi bi-x"></i>
                    </button>
                </div>
            </div>

            <b>Добавление фильма</b> <br>
            <!-- ТУТ ПОДКЛЮЧИЛ обработчик отправки формы -->
            <form @submit.prevent.stop="onMovieToAdd">
                <div class="row">
                    <div class="col">
                        <div class="form-floating">
                            <!-- ТУТ ПОДКЛЮЧИЛ movieToAdd.name -->
                            <input type="text" class="form-control" v-model="movieToAdd.title" required />
                            <label for="floatingInput">Название</label>
                        </div>
                    </div>
                    <div class="col-auto">
                        <!-- А ТУТ ПОДКЛЮЧИЛ К select -->
                        <div class="form-floating">
                            <select class="form-select" v-model="movieToAdd.category" required>
                                <option :value="c.id" v-for="c in categoryList">{{ c.title }}</option>
                            </select>
                            <label for="floatingInput">Категория</label>
                        </div>
                    </div>
                    <div class="col-auto">
                        <button class="btn btn-primary">
                            Добавить
                        </button>
                    </div>
                </div>
            </form>

            <div class="modal fade" id="editMovieModal" tabindex="-1">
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
                                <div class="col">
                                    <div class="form-floating">
                                        <input type="text" class="form-control" v-model="movieToEdit.title" />
                                        <label for="floatingInput">Название</label>
                                    </div>
                                </div>
                                <div class="col">
                                    <div class="form-floating">
                                        <input type="text" class="form-control" v-model="movieToEdit.description" />
                                        <label for="floatingInput">Описание</label>
                                    </div>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">
                                Закрыть
                            </button>
                            <button data-bs-dismiss="modal" type="button" class="btn btn-primary"
                                @click="onUpdateMovie">
                                Сохранить
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</template>

<style scoped lang="scss">
.movie-item {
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
    font-weight: 500;
    color: gray;
}
</style>
