from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Customer, OrderItem

from .models import Cart, CartItem, Order, Product

# Product listing
def product_list(request):
    products = Product.objects.all()
    return render(request, "shop/product_list.html", {"products": products})
@login_required
def add_product(request):
    if request.method == "POST":
        name = request.POST["name"]
        price = request.POST["price"]
        stock = request.POST["stock"]
        Product.objects.create(name=name, price=price, stock=stock)
        return redirect("product_list")
    return render(request, "shop/add_product.html")
@login_required
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == "POST":
        product.name = request.POST["name"]
        product.price = request.POST["price"]
        product.stock = request.POST["stock"]
        product.save()
        return redirect("product_list")
    return render(request, "shop/edit_product.html", {"product": product})
@login_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == "POST":
        product.delete()
        return redirect("product_list")
    return render(request, "shop/delete_product.html", {"product": product})
@login_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == "POST":
        order.status = request.POST["status"]
        order.save()
        return redirect("orders")
    return render(request, "shop/update_order.html", {"order": order})
@login_required
def view_profile(request):
    profile = get_object_or_404(Customer, user=request.user)
    return render(request, "shop/profile.html", {"profile": profile})

@login_required
def edit_profile(request):
    profile = get_object_or_404(Customer, user=request.user)
    if request.method == "POST":
        profile.phone_number = request.POST["phone_number"]
        profile.address = request.POST["address"]
        profile.save()
        return redirect("view_profile")
    return render(request, "shop/edit_profile.html", {"profile": profile})
@login_required
def delete_profile(request):
    profile = get_object_or_404(Customer, user=request.user)
    profile.delete()
    return redirect("login")

@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer__user=request.user)
    order.delete()
    return redirect("orders")

def get_user_cart(user):
    # Ensure only logged-in users can have a cart
    if not user.is_authenticated:
        return None
    cart, created = Cart.objects.get_or_create(user=user)
    return cart
# View cart
@login_required
def view_cart(request):
    cart = get_user_cart(request.user)
    total = sum(item.product.price * item.quantity for item in cart.items.all())
    return render(request, "shop/cart.html", {"cart": cart, "grand_total": total})
# Add to cart
@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    quantity = int(request.POST.get("quantity", 1))

    if quantity <= 0:
        return redirect("view_cart")

    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += quantity
    else:
        cart_item.quantity = quantity
        cart_item.price = product.price   # store product price at time of adding
    cart_item.save()
    return redirect("view_cart")

# Update cart
@login_required
def update_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    quantity = int(request.POST.get("quantity", 1))
    if quantity > 0:
        cart_item.quantity = quantity
        cart_item.save()
    else:
        cart_item.delete()
    return redirect("view_cart")


@login_required
def orders(request):
    customer = get_object_or_404(Customer, user=request.user)
    user_orders = Order.objects.filter(customer=customer)
    return render(request, "shop/orders.html", {"orders": user_orders})

@login_required
def update_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer__user=request.user)
    if request.method == "POST":
        order.status = request.POST.get("status")
        order.save()
        return redirect("orders")
    return render(request, "shop/update_order.html", {"order": order})

@login_required
def delete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer__user=request.user)
    order.delete()
    return redirect("orders")
# Remove item from cart
@login_required
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    cart_item.delete()
    return redirect("view_cart")

@receiver(post_save, sender=User)
def create_customer(sender, instance, created, **kwargs):
    if created:
        Customer.objects.create(user=instance)

@login_required
def edit_order_item(request, item_id):
    item = get_object_or_404(OrderItem, id=item_id, order__customer__user=request.user)
    if request.method == "POST":
        item.product = get_object_or_404(Product, id=request.POST["product"])
        item.quantity = request.POST["quantity"]
        item.price = request.POST["price"]
        item.save()
        return redirect("orders")  # back to orders list
    products = Product.objects.all()
    return render(request, "shop/edit_order_item.html", {"item": item, "products": products})

@login_required
def delete_order_item(request, item_id):
    item = get_object_or_404(OrderItem, id=item_id, order__customer__user=request.user)
    if request.method == "POST":
        item.delete()
        return redirect("orders")
    return render(request, "shop/delete_order_item.html", {"item": item})


@login_required
def add_order_item(request, order_id):
    order = get_object_or_404(Order, id=order_id, customer__user=request.user)

    if request.method == "POST":
        product_id = request.POST.get("product")
        quantity = int(request.POST.get("quantity"))
        product = get_object_or_404(Product, id=product_id)

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=product.price
        )
        return redirect("orders")  

    
    products = Product.objects.all()
    return render(request, "shop/add_order_item.html", {"order": order, "products": products})
@login_required
def delete_order_item(request, item_id):
    item = get_object_or_404(OrderItem, id=item_id, order__customer__user=request.user)
    if request.method == "POST":
        item.delete()
        return redirect("orders")
    return render(request, "shop/delete_order_item.html", {"item": item})
