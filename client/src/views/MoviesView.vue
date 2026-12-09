    <script setup>
    import { computed, ref, onBeforeMount } from 'vue'
    import axios from 'axios'
    import Cookies from 'js-cookie'
    import _ from 'lodash'

    const movieList = ref([]);
    async function fetchMovies() {
        const r = await axios.get("/api/movies/");
        movieList.value = r.data;
    }

    const categoryList = ref([]);
    async function fetchCategories() {
        const r = await axios.get("/api/categories/");
        categoryList.value = r.data;
    }
    const categoryById = computed(() => {
        return _.keyBy(categoryList.value, x => x.id);
    })

    const movieCats = ref([]);
    async function fetchMovieCats() {
        const r = await axios.get("/api/movie-categories/");
        movieCats.value = _.groupBy(r.data, x => x.movie);
    }

    onBeforeMount(async () => {
        await fetchMovies();
        await fetchCategories();
        await fetchMovieCats();
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
    })

    const movieToAdd = ref([]);
    const selectCategoryIds = ref([]);
    const moviePoster = ref();
    async function onMovieToAdd() {
        const formData = new FormData();

        formData.append('poster', moviePoster.value.files[0]);
        formData.set('title', movieToAdd.value.title);
        formData.set('description', movieToAdd.value.description);
        formData.set('duration', movieToAdd.value.duration);

        const movie = await axios.post("/api/movies/", formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        });

        const requests = selectCategoryIds.value.map(cat => {
            axios.post("/api/movie-categories/", {
                movie: movie.data.id,
                category: cat
            })
        })
        await Promise.all(requests);
        await fetchMovies();
        await fetchMovieCats();
    }

    const moviePosterUrl = ref();
    async function moviePosterChange() {
        moviePosterUrl.value = URL.createObjectURL(moviePoster.value.files[0]);
    }

    async function onRemoveClick(movie) {
        await axios.delete(`/api/movies/${movie.id}/`);
        await fetchMovies();
    }

    const movieToEdit = ref({});
    const checkedCategories = ref([]);
    const categoriesToEdit = ref([]);
    const moviePosterToEdit = ref();
    const moviePosterUrlToEdit = ref();
    async function onMovieEditClick(movie) {
        movieToEdit.value = { ...movie };
        moviePosterUrlToEdit.value = movie.poster;
        categoriesToEdit.value = movieCats.value[movie.id] || [];
        checkedCategories.value = categoriesToEdit.value.map(x => x.category);
    }

    async function moviePosterEditChanged() {
        moviePosterUrlToEdit.value = URL.createObjectURL(moviePosterToEdit.value.files[0]);
    }

    const moviePosterToView = ref();
    async function onPosterViewClick(poster) {
        moviePosterToView.value = poster;
    }

    async function onUpdateMovie() {
        const formData = new FormData();

        if (moviePosterToEdit.value.files > 0) {
            formData.append('poster', moviePosterToEdit.value.files[0]);
        }

        formData.set('title', movieToEdit.value.title);
        formData.set('description', movieToEdit.value.description);
        formData.set('duration', movieToEdit.value.duration);

        const r = await axios.put(`/api/movies/${movieToEdit.value.id}/`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        });
        // console.log(r.data);

        const oldLinks = categoriesToEdit.value;
        const oldCatIds = oldLinks.map(link => link.category);
        const newCatIds = checkedCategories.value;

        const idsToDelete = oldCatIds.filter(id => !newCatIds.includes(id));
        const idsToAdd = newCatIds.filter(id => !oldCatIds.includes(id));

        const deleteRequests = oldLinks
            .filter(link => idsToDelete.includes(link.category))
            .map(link => axios.delete(`/api/movie-categories/${link.id}/`));

        const addRequests = idsToAdd.map(catId =>
            axios.post("/api/movie-categories/", {
                movie: movieToEdit.value.id,
                category: catId
            })
        );

        await Promise.all([...deleteRequests, ...addRequests]);

        await fetchMovies();
        await fetchMovieCats();
    }

</script>

    <template>
        <div class="container-fluid p-2">
            <h1>Добавление фильма</h1>
            <!-- обработчик отправки формы -->
            <form @submit.prevent.stop="onMovieToAdd" class="container-fluid py-2 border rounded">
                <div class="row">
                    <div class="col">
                        <div class="form-floating">
                            <input type="text" class="form-control" placeholder="" v-model="movieToAdd.title" required
                                id="floatingInput" />
                            <label for="floatingInput">Название</label>
                        </div>
                    </div>
                    <div class="col">
                        <div class="form-floating">
                            <input type="text" class="form-control" placeholder="" v-model="movieToAdd.description"
                                required />
                            <label for="floatingInput">Описание</label>
                        </div>
                    </div>
                    <div class="col">
                        <div class="form-floating">
                            <input type="text" class="form-control" placeholder="" v-model="movieToAdd.duration"
                                required />
                            <label>Длительность</label>
                        </div>
                    </div>
                </div>
                <div class="row mt-2 justify-content-between">
                    <div class="col-auto">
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
                    <div class="col align-self-end pt-2">
                        <input type="file" class="form-control" ref="moviePoster" @change="moviePosterChange">
                        <div v-show="moviePosterUrl" class="d-flex justify-content-center">
                            <img v-bind:src="moviePosterUrl" class="rounded mt-2" width="50%" />
                        </div>
                    </div>
                    <div class="col-auto align-self-end pt-2">
                        <button class="btn btn-primary">
                            Добавить
                        </button>
                    </div>
                </div>
            </form>

            <h1>Список фильмов:</h1>
            <div v-for="movie in movieList" class="movie-item">
                <div>
                    <b>{{ movie.title }}</b> <br>
                    <div class="subtitle">
                        <b>Постер: </b> <br>
                        <div class="col-auto" style="cursor: pointer; border: 1px;" v-show="movie.poster" data-bs-toggle="modal" data-bs-target="#viewPosterModal" @click="onPosterViewClick(movie.poster)">
                            <img v-bind:src="movie.poster" width="30%" alt="poster">
                        </div>
                        <b>Описание: </b> {{ movie.description }} <br>
                        <b>Длительность: </b> {{ movie.duration }} <br>
                        <b>Категории подписки: </b>
                        <div v-for="movieCat in movieCats[movie.id]">
                            {{ categoryById[movieCat.category].title }}
                        </div>
                    </div>
                </div>
                <div class="buttons">
                    <button class="btn btn-primary m-1" @click="onMovieEditClick(movie)" data-bs-toggle="modal"
                        data-bs-target="#editMovieModal">
                        <i class="bi bi-pen-fill"></i>
                    </button>
                    <button class="btn btn-danger m-2" @click="onRemoveClick(movie)">
                        <i class="bi bi-x"></i>
                    </button>
                </div>
            </div>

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
                                        <input type="text" class="form-control" placeholder=""
                                            v-model="movieToEdit.title" required />
                                        <label for="floatingInput">Название</label>
                                    </div>
                                </div>
                                <div class="col">
                                    <div class="form-floating">
                                        <input type="text" class="form-control" placeholder=""
                                            v-model="movieToEdit.description" required />
                                        <label for="floatingInput">Описание</label>
                                    </div>
                                </div>
                            </div>
                            <div class="row mt-2">
                                <div class="col">
                                    <div class="form-floating">
                                        <input type="text" class="form-control" placeholder=""
                                            v-model="movieToEdit.duration" required />
                                        <label>Длительность</label>
                                    </div>
                                </div>
                                <div class="col">
                                    <input type="file" class="form-control" ref="moviePosterToEdit"
                                        @change="moviePosterEditChanged">
                                    <div class="d-flex justify-content-center">
                                        <img :src="moviePosterUrlToEdit" class="rounded mt-2" width="50%" />
                                    </div>
                                </div>
                            </div>
                            <div class="row">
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
                            <button data-bs-dismiss="modal" type="button" class="btn btn-primary"
                                @click="onUpdateMovie">
                                Сохранить
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <div class="modal fade" id="viewPosterModal" tabindex="-1">
                <div class="modal-dialog">
                    <div class="modal-content">
                        <div class="modal-header">
                            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                        </div>
                        <div class="modal-body">
                            <img v-bind:src="moviePosterToView" width="100%" alt="poster">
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
    font-weight: light;
    color: gray;
}
</style>
