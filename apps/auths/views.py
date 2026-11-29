from typing import Any 

from rest_framework_simplejwt.tokens import RefreshToken


from rest_framework.viewsets import ViewSet
from rest_framework.request import Request as DRFRequest
from rest_framework.response import Response as DRFResponse
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.status import (
    HTTP_200_OK, 
    HTTP_201_CREATED, 
)
from rest_framework_simplejwt.views import TokenRefreshView

from apps.auths.models import CustomUser
from apps.auths.serializers import (
    UserRegisterSerializer, 
    UserLoginSerializer, 
    UserProfileSerializer, 
)

class UserViewSet(ViewSet):
    """
    ViewSet for handling uset auth. 
    """
    queryset= CustomUser.objects
    permission_classes = (IsAuthenticated,)

    @action(
        methods=("POST",),
        detail=False,
        url_path="register", 
        url_name="register", 
        permission_classes=(AllowAny,), 
    )
    def register(
        self, 
        request:DRFRequest ,
        *args: Any , 
        **kwargs: Any,
    ) -> DRFResponse:
        """
        Registers a new user.
        """
        serializer: UserRegisterSerializer = UserRegisterSerializer(
            data = request.data,
        )
        serializer.is_valid(raise_exception=True)
        new_user: CustomUser=serializer.save()

        return DRFResponse(
            data={
                "id": new_user.id, 
                "email": new_user.email, 
                "first_name" : new_user.first_name, 
                "last_name": new_user.last_name, 
            }, 
            status=HTTP_201_CREATED, 
        )
    @action(
        methods=("POST",),
        detail=False, 
        url_path="login", 
        url_name="login", 
        permission_classes=(AllowAny,), 
    )
    
    def login(
        self, 
        request:DRFRequest, 
        *args: Any, 
        **kwargs:Any, 
    ) -> DRFResponse:
        """
        Handles user login. 
        """
        serializer: UserLoginSerializer = UserLoginSerializer(
            data=request.data,
        )
        serializer.is_valid(raise_exception=True)
        user: CustomUser = serializer.validated_data["user"]

        refresh_token: RefreshToken = RefreshToken.for_user(user)
        access_token: str = str(refresh_token.access_token)

        response: DRFResponse = DRFResponse(
            data={
                "id": user.id, 
                "email" : user.email, 
                "first_name" : user.first_name, 
                "last_name" : user.last_name, 
            }, 
            status=HTTP_200_OK, 
        )
        response["X-Access-Token"] = access_token
        response["X-Refresh-Token"] = refresh_token

        return response 

    @action(
        detail=False,
        methods=("GET", "PATCH"), 
        url_path="me", 
        permission_classes=(IsAuthenticated,), 
    )
    def me(self, request: DRFRequest) -> DRFResponse:
        """
        Retrieve or update the authenticated user's profile.
        """
        if request.method == "GET": 
            serializer = UserProfileSerializer(instance=request.user)
            return DRFResponse(serializer.data, status=HTTP_200_OK)
        serializer = UserProfileSerializer(
            instance=request.user, 
            data=request.data, 
            partial=True, 
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return DRFResponse(serializer.data, status=HTTP_200_OK)
    

class UserTokenRefreshView(TokenRefreshView):
    """
    Refresh the access token and return it in the response header.
    """

    def post(self, request: DRFRequest, *args: Any, **kwargs:Any) -> DRFResponse:
        response = super().post(request, *args, **kwargs)

        if response.status_code == HTTP_200_OK:
            access_token = response.data.pop("access", None)

            if access_token:
                response["X-Access-Token"] = access_token
        
        return response
    
