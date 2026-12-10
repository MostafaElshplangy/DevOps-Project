"""Cart API views.

All business rules (stock checks, product availability, merging) live in
``CartService``; the views only translate HTTP to service calls and wrap the
result in the standard ``{"success": true, "data": ...}`` envelope.
"""

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Cart
from .serializers import AddToCartSerializer, CartSerializer, UpdateCartItemSerializer
from .services import CartService
from .throttles import CartAnonThrottle, CartUserThrottle


def cart_payload(cart, request=None):
    """Serialize a cart inside the standard success envelope."""
    return {
        "success": True,
        "data": CartSerializer(cart, context={"request": request}).data,
    }


class BaseCartView(APIView):
    permission_classes = [AllowAny]

    def get_cart(self, request) -> Cart:
        return CartService.get_or_create_cart(request)


class CartView(BaseCartView):
    throttle_classes = [CartUserThrottle, CartAnonThrottle]

    def get(self, request):
        return Response(cart_payload(self.get_cart(request), request))

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart = self.get_cart(request)
        CartService.add_item(
            cart,
            product_id=serializer.validated_data["product_id"],
            quantity=serializer.validated_data["quantity"],
        )
        return Response(cart_payload(cart, request), status=status.HTTP_201_CREATED)


class CartItemView(BaseCartView):
    throttle_classes = [CartUserThrottle, CartAnonThrottle]

    def patch(self, request, pk):
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart = self.get_cart(request)
        try:
            CartService.update_quantity(
                cart,
                item_id=pk,
                quantity=serializer.validated_data["quantity"],
            )
        except ValueError:
            return Response(
                {"success": False, "message": "Item not found in this cart."},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(cart_payload(cart, request))

    def delete(self, request, pk):
        cart = self.get_cart(request)
        CartService.remove_item(cart, item_id=pk)
        return Response(cart_payload(cart, request))


class ClearCartView(BaseCartView):
    def delete(self, request):
        cart = self.get_cart(request)
        CartService.clear_cart(cart)
        return Response(cart_payload(cart, request))


class MergeCartView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        session_key = request.data.get("session_key")
        if not session_key:
            return Response(
                {"success": False, "message": "session_key is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        guest_cart = Cart.objects.filter(session_key=session_key).first()
        if guest_cart is None:
            return Response(
                {"success": False, "message": "Guest cart not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        user_cart = CartService.get_or_create_cart(request)
        CartService.merge_cart(guest_cart=guest_cart, user_cart=user_cart)
        return Response(cart_payload(user_cart, request))
