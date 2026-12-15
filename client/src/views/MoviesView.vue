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

    const movieCats = ref({});
    async function fetchMovieCats() {
        const r = await axios.get("/api/movie-categories/");
        movieCats.value = _.groupBy(r.data, x => x.movie);
    }

    const moviePosters = ref({});
    async function fetchMoviePosters() {
        const r = await axios.get("/api/posters/");
        moviePosters.value = _.groupBy(r.data, x => x.movie);
    }

    onBeforeMount(async () => {
        await fetchMovies();
        await fetchCategories();
        await fetchMovieCats();
        await fetchMoviePosters();
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get('csrftoken');
    })

    const movieToAdd = ref({});
    const selectCategoryIds = ref([]);

    const selectPosterIndex = ref(0);
    const moviePostersToAdd = ref([]);
    async function onMovieToAdd() {
        const movie = await axios.post("/api/movies/", {
            ...movieToAdd.value
        });

        const categoryRequests = selectCategoryIds.value.map(cat => {
            axios.post("/api/movie-categories/", {
                movie: movie.data.id,
                category: cat
            })
        })

        const posterRequests = moviePostersToAdd.value.map((p, index) => {
            const formData = new FormData();
            formData.append("image", p.image);
            formData.set("movie", movie.data.id);
            formData.set("is_main", index === selectPosterIndex.value ? true : false);
            axios.post("/api/posters/", formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            });
        });
        await Promise.all([...categoryRequests, ...posterRequests]);
        await fetchMovies();
        await fetchMovieCats();
        await fetchMoviePosters();
    }

    function moviePosterChange(event) {
        const newFiles = [...event.target.files];
        for (var file of newFiles) {
            const isDuplicate = moviePostersToAdd.value.some(x =>
                x.image.name === file.name && x.image.size === file.size
            )
            if (isDuplicate) continue;

            moviePostersToAdd.value.push({
                image: file,
                is_main: false,
                posterUrl: URL.createObjectURL(file)
            });
        };
    }

    function moviePosterRemove(poster) {
        const posterIndexToRemove = moviePostersToAdd.value.indexOf(poster);
        moviePostersToAdd.value.splice(posterIndexToRemove, 1);
    }

    async function onRemoveClick(movie) {
        await axios.delete(`/api/movies/${movie.id}/`);
        await fetchMovies();
    }

    const movieToEdit = ref({});
    const checkedCategories = ref([]);
    const categoriesToEdit = ref([]);
    const existingPosters = ref([]);
    const newPostersToEdit = ref([]);
    const mainPosterIndexToEdit = ref(0);
    const moviePosterToEdit = ref();
    /**
     * Получаем данные о фильме по нажатию по кнопки edit
     * @param movie
     */
    async function onMovieEditClick(movie) {
        movieToEdit.value = { ...movie };
        categoriesToEdit.value = movieCats.value[movie.id] || [];
        checkedCategories.value = categoriesToEdit.value.map(x => x.category);

        existingPosters.value = moviePosters.value[movie.id] || [];
        newPostersToEdit.value = [];

        const mainIdx = existingPosters.value.findIndex(p => p.is_main);
        mainPosterIndexToEdit.value = mainIdx >= 0 ? mainIdx : 0;
    }

    function removeNewPoster(index) {
        newPostersToEdit.value.splice(index, 1);
        if (mainPosterIndexToEdit.value === existingPosters.value.length + index) {
            mainPosterIndexToEdit.value = 0;
        }
    }

    async function removeExistingPoster(poster, index) {
        await axios.delete(`/api/posters/${poster.id}/`);
        existingPosters.value.splice(index, 1);
        if (mainPosterIndexToEdit.value === index) {
            mainPosterIndexToEdit.value = 0;
        }
    }

    async function moviePosterEditChanged(event) {
        const newFiles = [...event.target.files];

        for (var file of newFiles) {
            const isDuplicate = newPostersToEdit.value.some(
                x => x.image.name === file.name && x.image.size === file.size
            );
            if (isDuplicate) continue;

            newPostersToEdit.value.push({
                image: file,
                posterUrl: URL.createObjectURL(file)
            });
        }
    }

    const moviePostersToView = ref();
    function onPosterViewClick(movieId) {
        moviePostersToView.value = moviePosters.value[movieId];
    }

    async function onUpdateMovie() {
        const movieData = new FormData();
        movieData.set('title', movieToEdit.value.title);
        movieData.set('description', movieToEdit.value.description);
        movieData.set('duration', movieToEdit.value.duration);

        await axios.put(`/api/movies/${movieToEdit.value.id}/`, movieData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        });

        const oldLinks = categoriesToEdit.value;
        const oldCatIds = oldLinks.map(l => l.category);
        const newCatIds = checkedCategories.value;

        const idsToDelete = oldCatIds.filter(id => !newCatIds.includes(id));
        const idsToAdd = newCatIds.filter(id => !oldCatIds.includes(id));

        const deleteCatRequests = oldLinks
            .filter(link => idsToDelete.includes(link.category))
            .map(link => axios.delete(`/api/movie-categories/${link.id}/`));

        const addCatRequests = idsToAdd.map(catId =>
            axios.post('/api/movie-categories/', {
                movie: movieToEdit.value.id,
                category: catId
            })
        );

        await Promise.all([...deleteCatRequests, ...addCatRequests]);

        const addPosterRequests = newPostersToEdit.value.map((p, index) => {
            const fd = new FormData();
            fd.append('image', p.image);
            fd.set('movie', movieToEdit.value.id);

            const globalIndex = existingPosters.value.length + index;
            const isMain = globalIndex === mainPosterIndexToEdit.value;
            fd.set('is_main', isMain ? 'true' : 'false');

            return axios.post('/api/posters/', fd, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
        });

        await Promise.all(addPosterRequests);

        const mainIdx = mainPosterIndexToEdit.value;
        const isMainFromExisting = mainIdx < existingPosters.value.length;
        const mainPosterId = isMainFromExisting ? existingPosters.value[mainIdx].id : null;

        const updatePosterRequests = existingPosters.value.map(p => {
            const fd = new FormData();
            fd.set('movie', movieToEdit.value.id);
            fd.set('is_main', p.id === mainPosterId ? 'true' : 'false');
            return axios.put(`/api/posters/${p.id}/`, fd, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
        });

        await Promise.all(updatePosterRequests);

        await fetchMovies();
        await fetchMovieCats();
        await fetchMoviePosters();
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
                        <h3>Категории</h3>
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
                    <div class="col">
                        <h3>Постеры</h3>
                        <input type="file" multiple class="form-control" accept="image/png, image/jpeg"
                            @change="moviePosterChange" />
                        <div v-for="(poster, index) in moviePostersToAdd" :key="index"
                            class="movie-item align-items-center mt-2">
                            <div class="col-auto">
                                <img :src="poster.posterUrl" alt="poster" width="30%" class="rounded" />
                            </div>
                            <div class="buttons">
                                <button class="btn btn-danger m-2" @click="moviePosterRemove(poster)">
                                    <i class="bi bi-x"></i>
                                </button>
                                <div class="form-check ms-3">
                                    <input class="form-check-input" type="radio" :value="index"
                                        v-model="selectPosterIndex">
                                    <label class="form-check-label">
                                        Сделать основным
                                    </label>
                                </div>
                            </div>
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
                        <div v-for="poster in moviePosters[movie.id]">
                            <div class="col" v-show="poster.is_main">
                                <img data-bs-toggle="modal" data-bs-target="#viewPosterModal"
                                    @click="onPosterViewClick(movie.id)" style="cursor: pointer;"
                                    v-bind:src="poster.image" class="rounded" width="30%" alt="poster" />
                            </div>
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
                            </div>

                            <div class="row mt-2">
                                <div class="col">
                                    <label>Добавить постеры</label>
                                    <input type="file" multiple class="form-control" accept="image/png, image/jpeg"
                                        @change="moviePosterEditChanged" />
                                </div>
                            </div>

                            <div v-for="(poster, index) in existingPosters" :key="poster.id"
                                class="movie-item align-items-center mt-2">
                                <div class="col-auto">
                                    <img :src="poster.image" alt="poster" width="80" class="rounded" />
                                </div>
                                <div class="buttons">
                                    <div class="form-check ms-3">
                                        <input class="form-check-input" type="radio" :value="index"
                                            v-model="mainPosterIndexToEdit">
                                        <label class="form-check-label">Сделать основным</label>
                                    </div>
                                    <button class="btn btn-danger m-2" @click="removeExistingPoster(poster, index)">
                                        <i class="bi bi-x"></i>
                                    </button>
                                </div>
                            </div>
                            <div v-for="(poster, index) in newPostersToEdit" :key="'new' + index"
                                class="movie-item align-items-center mt-2">
                                <div class="col-auto">
                                    <img :src="poster.posterUrl" alt="poster" width="80" class="rounded" />
                                </div>
                                <div class="buttons">
                                    <div class="form-check ms-3">
                                        <input class="form-check-input" type="radio"
                                            :value="existingPosters.length + index" v-model="mainPosterIndexToEdit">
                                        <label class="form-check-label">Сделать основным</label>
                                    </div>
                                    <button class="btn btn-danger m-2" @click="removeNewPoster(index)">
                                        <i class="bi bi-x"></i>
                                    </button>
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
                            <div id="carouselPosters" class="carousel slide">
                                <div class="carousel-inner">
                                    <div v-for="poster in moviePostersToView" :key="poster.id" class="carousel-item"
                                        :class="{ active: poster.is_main }">
                                        <img :src="poster.image" style="width: 100%;" alt="poster">
                                    </div>
                                </div>
                                <button class="carousel-control-prev" type="button" data-bs-target="#carouselPosters"
                                    data-bs-slide="prev">
                                    <span class="carousel-control-prev-icon"></span>
                                </button>
                                <button class="carousel-control-next" type="button" data-bs-target="#carouselPosters"
                                    data-bs-slide="next">
                                    <span class="carousel-control-next-icon"></span>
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
    display: flex;
    align-items: center;
    justify-content: end;
}

.subtitle {
    font-size: small;
    font-weight: light;
    color: gray;
}
</style>
