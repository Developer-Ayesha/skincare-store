import json
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from .utils import create_jwt, decode_jwt
from .models import Product, AppUser, Cart, CartItem, Order, OrderItem


def jsonify_python(obj, status=200):
    return JsonResponse(obj, safe=False, status=status)


def list_products(request):
    prods = [p.to_dict() for p in Product.objects.all()]
    return jsonify_python(prods)


def get_product(request, product_id):
    try:
        p = Product.objects.get(pk=product_id)
    except Product.DoesNotExist:
        return JsonResponse({"error": "Product not found"}, status=404)
    return jsonify_python(p.to_dict())


@csrf_exempt
def create_product(request):
    if request.method != "POST":
        return HttpResponseBadRequest()
    body = json.loads(request.body)
    p = Product.objects.create(
        title=body.get("title"),
        description=body.get("description", ""),
        price=body.get("price", 0),
        stock=int(body.get("stock", 0)),
        images=body.get("images", []),
        category=body.get("category", "general"),
    )
    return JsonResponse({"id": p.id}, status=201)


@csrf_exempt
def register(request):
    if request.method != "POST":
        return HttpResponseBadRequest()
    body = json.loads(request.body)
    if AppUser.objects.filter(email=body.get("email")).exists():
        return JsonResponse({"error": "User exists"}, status=400)
    user = AppUser.objects.create(
        name=body.get("name"),
        email=body.get("email"),
        password=body.get("password"),
    )
    # create empty cart
    Cart.objects.create(user=user)
    token = create_jwt({"user_id": user.id, "email": user.email})
    return JsonResponse({"token": token}, status=201)


@csrf_exempt
def login(request):
    if request.method != "POST":
        return HttpResponseBadRequest()
    body = json.loads(request.body)
    try:
        user = AppUser.objects.get(email=body.get("email"))
    except AppUser.DoesNotExist:
        return JsonResponse({"error": "Invalid credentials"}, status=401)
    if user.password != body.get("password"):
        return JsonResponse({"error": "Invalid credentials"}, status=401)
    token = create_jwt({"user_id": user.id, "email": user.email})
    return JsonResponse({"token": token})


@csrf_exempt
def add_to_cart(request):
    if request.method != "POST":
        return HttpResponseBadRequest()
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    data = decode_jwt(token)
    if not data:
        return JsonResponse({"error": "Unauthorized"}, status=401)
    body = json.loads(request.body)
    user_id = data["user_id"]
    try:
        user = AppUser.objects.get(pk=user_id)
    except AppUser.DoesNotExist:
        return JsonResponse({"error": "Unauthorized"}, status=401)
    cart, _ = Cart.objects.get_or_create(user=user)
    product = Product.objects.get(pk=body["product_id"])
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.qty += int(body.get("qty", 1))
    else:
        item.qty = int(body.get("qty", 1))
    item.save()
    return JsonResponse({"ok": True})


def get_cart(request):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    data = decode_jwt(token)
    if not data:
        return JsonResponse({"error": "Unauthorized"}, status=401)
    user_id = data["user_id"]
    try:
        user = AppUser.objects.get(pk=user_id)
    except AppUser.DoesNotExist:
        return JsonResponse({"error": "Unauthorized"}, status=401)
    cart, _ = Cart.objects.get_or_create(user=user)
    items = []
    for it in cart.items.select_related('product').all():
        items.append({
            'product': it.product.to_dict(),
            'qty': it.qty,
        })
    return jsonify_python(items)


@csrf_exempt
def create_order(request):
    if request.method != "POST":
        return HttpResponseBadRequest()
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    data = decode_jwt(token)
    if not data:
        return JsonResponse({"error": "Unauthorized"}, status=401)
    body = json.loads(request.body)
    user_id = data["user_id"]
    try:
        user = AppUser.objects.get(pk=user_id)
    except AppUser.DoesNotExist:
        return JsonResponse({"error": "Unauthorized"}, status=401)
    order = Order.objects.create(user=user, total=body.get('total', 0))
    for it in body.get('items', []):
        prod = Product.objects.get(pk=it['product']['id'])
        OrderItem.objects.create(order=order, product=prod, qty=it.get('qty', 1), price=prod.price)
    # clear cart
    Cart.objects.filter(user=user).update()
    CartItem.objects.filter(cart__user=user).delete()
    return JsonResponse({"order_id": order.id}, status=201)
