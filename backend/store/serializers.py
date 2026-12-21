from urllib.parse import unquote
from rest_framework import serializers
from store.models import Category,Product,Color,Size,Gallery,Specification,ProductFaq,Review,Wishlist,Cart,CartOrder,CartOrderItem,Coupon,Notification,UpcomingProduct
from vendor.models import Vendor
from userauths.serializer import ProfileSerializer


def _clean_image_url(url):
    if not url or not isinstance(url, str):
        return url
    decoded = unquote(url)
    if 'media/http://' in decoded or 'media/https://' in decoded:
        idx = decoded.find('media/http')
        return decoded[idx + 6:]
    if 'media/http:/' in decoded:
        idx = decoded.find('media/http:/')
        return 'http://' + decoded[idx + 12:].lstrip('/')
    if 'media/https:/' in decoded:
        idx = decoded.find('media/https:/')
        return 'https://' + decoded[idx + 13:].lstrip('/')
    if decoded.startswith(('http://', 'https://')) and ('%3F' in url or '%26' in url or '%3D' in url or '%3f' in url or '%26' in url or '%3d' in url):
        return decoded
    return url


def _clean_nested_images(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if key in ('image', 'product_image', 'vendor_image') and isinstance(value, str):
                data[key] = _clean_image_url(value)
            elif isinstance(value, (dict, list)):
                _clean_nested_images(value)
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                _clean_nested_images(item)
    return data

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model=Category
        fields='__all__'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if 'image' in data:
            data['image'] = _clean_image_url(data['image'])
        return data

class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model=Color
        fields='__all__'

class SizeSerializer(serializers.ModelSerializer):
    class Meta:
        model=Size
        fields='__all__'

class GallerySerializer(serializers.ModelSerializer):
    class Meta:
        model=Gallery
        fields='__all__'

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if 'image' in data:
            data['image'] = _clean_image_url(data['image'])
        return data

class SpecificationSerializer(serializers.ModelSerializer):
    class Meta:
        model=Specification
        fields='__all__'

class ProductFaqSerializer(serializers.ModelSerializer):    
    class Meta:
        model=ProductFaq
        fields='__all__'
        
    def __init__(self, *args, **kwargs):
        super(ProductFaqSerializer, self).__init__(*args, **kwargs)
        request=self.context.get('request')
        if request and request.method=='POST':
            self.Meta.depth=0
        else:
            self.Meta.depth=3

class ReviewSerializer(serializers.ModelSerializer): 
    profile= ProfileSerializer()  
    class Meta:
        model=Review
        fields=["id","review","rating","user","profile","date"]
    
    def __init__(self, *args, **kwargs):
        super(ReviewSerializer, self).__init__(*args, **kwargs)
        request=self.context.get('request')
        if request and request.method=='POST':
            self.Meta.depth=0
        else:
            self.Meta.depth=3

class WishlistSerializer(serializers.ModelSerializer):    
    class Meta:
        model=Wishlist
        fields='__all__'
        
    def __init__(self, *args, **kwargs):
        super(WishlistSerializer, self).__init__(*args, **kwargs)
        request=self.context.get('request')
        if request and request.method=='POST':
            self.Meta.depth=0
        else:
            self.Meta.depth=3

    def to_representation(self, instance):
        return _clean_nested_images(super().to_representation(instance))

class CartSerializer(serializers.ModelSerializer):    
    class Meta:
        model=Cart
        fields='__all__'
        
    def __init__(self, *args, **kwargs):
        super(CartSerializer, self).__init__(*args, **kwargs)
        request=self.context.get('request')
        if request and request.method=='POST':
            self.Meta.depth=0
        else:
            self.Meta.depth=3

    def to_representation(self, instance):
        return _clean_nested_images(super().to_representation(instance))
            


class CartOrderItemSerializer(serializers.ModelSerializer):    
    class Meta:
        model=CartOrderItem
        fields='__all__'
        
    def __init__(self, *args, **kwargs):
        super(CartOrderItemSerializer, self).__init__(*args, **kwargs)
        request=self.context.get('request')
        if request and request.method=='POST':
            self.Meta.depth=0
        else:
            self.Meta.depth=1

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if 'product' in data and isinstance(data['product'], dict) and 'image' in data['product']:
            data['product']['image'] = _clean_image_url(data['product']['image'])
        return data

class CartOrderSerializer(serializers.ModelSerializer):  
    orderitem=CartOrderItemSerializer(many=True,read_only=True)
    class Meta:
        model=CartOrder
        fields='__all__'
        
    def __init__(self, *args, **kwargs):
        super(CartOrderSerializer, self).__init__(*args, **kwargs)
        request=self.context.get('request')
        if request and request.method=='POST':
            self.Meta.depth=0
        else:
            self.Meta.depth=1
            
class CouponSerializer(serializers.ModelSerializer):    
    used_count = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model=Coupon
        fields='__all__'
    
    def get_used_count(self, obj):
        try:
            return obj.user_by.count()
        except Exception:
            return 0

    def __init__(self, *args, **kwargs):
        super(CouponSerializer, self).__init__(*args, **kwargs)
        request=self.context.get('request')
        if request and request.method in ['POST', 'PUT', 'PATCH']:
            self.Meta.depth=0
        else:
            self.Meta.depth=3

class NotificationSerializer(serializers.ModelSerializer):    
    class Meta:
        model=Notification
        fields='__all__'
    
    def __init__(self, *args, **kwargs):
        super(NotificationSerializer, self).__init__(*args, **kwargs)
        request=self.context.get('request')
        if request and request.method=='POST':
            self.Meta.depth=0
        else:
            self.Meta.depth=3
        
class ProductSerializer(serializers.ModelSerializer):
    gallery=GallerySerializer(many=True,read_only=True)
    color=ColorSerializer(many=True,read_only=True)
    specification=SpecificationSerializer(many=True,read_only=True)
    size=SizeSerializer(many=True,read_only=True)

    class Meta:
        model=Product
        fields=[
            'id','title','image','description','category',
            'price','old_price','shipping_amount','stock_qty',
            'in_stock','status','featured','views','rating',
            'vendor','gallery','color','size','specification',
            'product_rating','rating_count','pid','slug','date',
        ]

    def __init__(self, *args, **kwargs):
        super(ProductSerializer, self).__init__(*args, **kwargs)
        request = self.context.get('request')
        if request and request.method == 'POST':
            self.Meta.depth = 0
        else:
            self.Meta.depth = 1

    def to_representation(self, instance):
        return _clean_nested_images(super().to_representation(instance))

class VendorSerializer(serializers.ModelSerializer):
    class Meta:
        model=Vendor
        fields='__all__'
        
    def __init__(self, *args, **kwargs):
        super(VendorSerializer, self).__init__(*args, **kwargs)
        request = self.context.get('request')
        if request and request.method == 'POST':
            self.Meta.depth = 0
        else:
            self.Meta.depth = 1

    def to_representation(self, instance):
        return _clean_nested_images(super().to_representation(instance))


class SummarySerializer(serializers.Serializer):
    products= serializers.IntegerField()
    orders=serializers.IntegerField()
    revenue=serializers.DecimalField(max_digits=12, decimal_places=2)

class EarningSerializer(serializers.Serializer):
    monthly_revenue =serializers.DecimalField(max_digits=12, decimal_places=2)
    total_revenue=serializers.DecimalField(max_digits=12,decimal_places=2)   

class CouponSummarySerializer(serializers.Serializer):
    total_coupons=serializers.IntegerField()
    active_coupons=serializers.IntegerField()
class NotificationSummarySerializer(serializers.Serializer):
    un_read_noti=serializers.IntegerField()
    read_noti=serializers.IntegerField()
    all_noti=serializers.IntegerField()

class UpcomingProductSerializer(serializers.ModelSerializer):
    vendor_name = serializers.CharField(source='vendor.name', read_only=True)
    vendor_slug = serializers.CharField(source='vendor.slug', read_only=True)
    vendor_image = serializers.SerializerMethodField(read_only=True)
    category_title = serializers.CharField(source='category.title', read_only=True)

    class Meta:
        model = UpcomingProduct
        fields = '__all__'

    def get_vendor_image(self, obj):
        if obj.vendor and obj.vendor.image:
            try:
                return _clean_image_url(obj.vendor.image.url)
            except Exception:
                return None
        return None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if 'image' in data:
            data['image'] = _clean_image_url(data['image'])
        return data