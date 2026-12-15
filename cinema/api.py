from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins

from cinema.models import Category, Category2Movie, Movie, Poster, Subscription, Subscription2Category, Subscription2User, UserProfile
from cinema.serializers import Category2MovieSerializer, CategorySerializer, MovieSerializer, PosterSerializer, Sub2CatSerializer, Subscription2UserSerializer, SubscriptionSerializer, UserProfileSerializer

class Subscription2UserViewset(
    mixins.ListModelMixin, 
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Subscription2User.objects.all()
    serializer_class = Subscription2UserSerializer

class MovieViewset(
    mixins.ListModelMixin, 
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Movie.objects.all()
    serializer_class = MovieSerializer

class PosterViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    mixins.RetrieveModelMixin,
    GenericViewSet
):
    queryset = Poster.objects.all()
    serializer_class = PosterSerializer
    
class Category2MovieViewset(
    mixins.ListModelMixin, 
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Category2Movie.objects.all()
    serializer_class = Category2MovieSerializer

class Sub2CatViewset(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Subscription2Category.objects.all()
    serializer_class = Sub2CatSerializer

class CategoryViewset(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin, 
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

class SubscriptionViewset(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer


class UserProfileViewset(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    GenericViewSet
):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer