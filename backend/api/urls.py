from django.urls import path

from userauths import views as userauths_views
from rest_framework_simplejwt.views import TokenRefreshView
from store import views as store_views
from customer import views as customer_views
from vendor import views as vendor_views

urlpatterns =[
    path('user/token/',userauths_views.MyTokenObtainPairView.as_view()),
    path('user/token/refresh/',TokenRefreshView.as_view()),
    path('user/register/',userauths_views.RegisterView.as_view()),
    path('user/password-reset/',userauths_views.PasswordRestEmailVerify.as_view()),
    path('user/password-reset/<path:email>/',userauths_views.PasswordRestEmailVerify.as_view()),
    path('user/password-change/',userauths_views.PasswordChangeView.as_view(), name='password_change'),
    path('user/account-password-change/',userauths_views.AccountPasswordUpdateView.as_view(), name='account_password_change'),
    path('user/profile/<user_id>/',userauths_views.ProfileView.as_view()),
    
    #Store Endpoints
    path('category/',store_views.CategoryListAPIView.as_view()),
    path('products/',store_views.ProductListAPIView.as_view()),
    path('products/<slug>/',store_views.ProductDetailAPIView.as_view()),
    path('cart-view/',store_views.CartAPIView.as_view()),
    path('cart-list/<str:cart_id>/<int:user_id>/',store_views.CartListAPIView.as_view()),
    path('cart-list/<str:cart_id>/',store_views.CartListAPIView.as_view()),
    path('cart-detail/<str:cart_id>/',store_views.CartDetailAPIView.as_view()),
    path('cart-detail/<str:cart_id>/<int:user_id>/',store_views.CartDetailAPIView.as_view()),
    path('cart-delete/<str:cart_id>/<int:item_id>/<int:user_id>/',store_views.CartDeleteAPIView.as_view()),
    path('cart-delete/<str:cart_id>/<int:item_id>/',store_views.CartDeleteAPIView.as_view()),
    path('create-order/',store_views.CreateOrderAPIView.as_view()),
    path('checkout/<order_oid>/',store_views.CheckoutAPIView.as_view()),
    path('coupon/',store_views.CouponAPIView.as_view()),
    path('reviews/<int:product_id>/' ,store_views.ReviewListAPIView.as_view()),
    path('search/' ,store_views.SearchProductAPIView.as_view()),
    path('upcoming-products/', store_views.UpcomingProductListAPIView.as_view()),
    path('upcoming-products/create/', store_views.UpcomingProductCreateAPIView.as_view()),
    path('upcoming-products/<int:pk>/', store_views.UpcomingProductActionAPIView.as_view()),
    path('vendor/upcoming-products/<str:vendor_id>/', store_views.VendorUpcomingProductListAPIView.as_view()),
    
    #Payment Endpoints
    path('stripe-checkout/<str:order_oid>/',store_views.StripeCheckoutView.as_view()),
    path('payment-success/<str:order_oid>/',store_views.PaymentSuccessView.as_view()),
    
    #Customer Endpoints
    path('customer/orders/<user_id>/',customer_views.OrdersAPIView.as_view()),
    path('customer/orders/<user_id>/<order_oid>/',customer_views.OrderDetailAPIView.as_view()),
    path('customer/wishlist/<user_id>/',customer_views.WishlistAPIView.as_view()),
    path('customer/notification/<user_id>/',customer_views.CustomerNotification.as_view()),
    path('customer/notification/<user_id>/<noti_id>',customer_views.MarkCustomerNotificationAsSeen.as_view()),
    path('products/category/<int:category_id>/',customer_views.FilterProductByCategory.as_view()),
    
    
    # Vendor Dashboard Endpoints
    path('vendor/me/', vendor_views.MyVendorProfileView.as_view()),
    path('vendor/stats/<vendor_id>/', vendor_views.DashboardStatsAPIView.as_view()),
    path('vendor/stats/<vendor_id>', vendor_views.DashboardStatsAPIView.as_view()),
    path('vendor-orders-chart/<vendor_id>/', vendor_views.MonthlyOrderChartAPIView),
    path('vendor-product-chart/<vendor_id>/', vendor_views.MonthlyProductChartAPIView),
    path('vendor/orders/<vendor_id>/', vendor_views.ProductAPIView.as_view()),
    path('vendor/orders-list/<vendor_id>/', vendor_views.VendorOrdersListView.as_view()),
    path('vendor/orders/<vendor_id>/<order_oid>/', vendor_views.OrderAPIView.as_view()),
    path('vendor-product/<vendor_id>/', vendor_views.FilterProductAPIView.as_view()),
    path('vendor-earning/<vendor_id>/', vendor_views.EarningAPIView.as_view()),
    path('vendor-monthly-earning/<vendor_id>/', vendor_views.MonthlyEarningTracker),
    path('vendor/payouts/<vendor_id>/', vendor_views.VendorPayoutListCreateView.as_view()),
    path('vendor/bank-settings/<vendor_id>/', vendor_views.VendorBankUpdateView.as_view()),
    path('vendor-reviews/<vendor_id>/', vendor_views.ReviewListAPIView.as_view()),
    path('vendor-reviews/<vendor_id>/<review_id>/', vendor_views.ReviewDetailAPIView.as_view()),
    path('vendor-coupon-list/<vendor_id>/', vendor_views.CouponListCreateAPIView.as_view()),
    path('vendor-coupon-detail/<vendor_id>/<coupon_id>/', vendor_views.CouponDetailAPIView.as_view()),
    path('vendor-coupon-toggle/<vendor_id>/<coupon_id>/', vendor_views.VendorCouponToggleStatusView.as_view()),
    path('vendor-coupon-stats/<vendor_id>/', vendor_views.CouponStatsAPIView.as_view()),
    path('vendor-unseen-notification/<vendor_id>/', vendor_views.NotificationUnseenAPIView.as_view()),
    path('vendor-seen-notification/<vendor_id>/', vendor_views.NotificationSeenAPIView.as_view()),
    path('vendor-notification-summary/<vendor_id>/', vendor_views.NotificationSummaryAPIView.as_view()),
    path('vendor-notification-mark-as-seen/<vendor_id>/', vendor_views.NotificationVendorMarkAsSeen.as_view()),
    path('vendor-settings/<int:pk>/', vendor_views.VendorProfileUpdateView.as_view()),
    path('vendor-shop-settings/<int:pk>/', vendor_views.ShopUpdateView.as_view()),
    path('shop/<vendor_slug>/', vendor_views.ShopAPIView.as_view()),
    path('vendor-product/<vendor_slug>/', vendor_views.ShopProductAPIView.as_view()),
    path('vendor-create-product/', vendor_views.ProductCreateView.as_view()),
    path('vendor-update-product/<vendor_id>/<product_pid>/', vendor_views.ProducUpdateView.as_view()),
    path('vendor-delete-product/', vendor_views.ProductDeleteAPIView.as_view()),
    
    path('vendor/request/',vendor_views.VendorRequestCreateView.as_view(), name='vendor-request-create'),
    path('vendor/request/me/', vendor_views.MyVendorRequestView.as_view(), name='vendor-request-me'),
    path('vendor/requests/', vendor_views.VendorRequestListView.as_view(), name='vendor-request-list'),
    path('vendor/request/<int:pk>/approve/', vendor_views.ApproveVendorRequestView.as_view(), name='vendor-request-approve'),
    path('vendor/request/<int:pk>/reject/', vendor_views.RejectVendorRequestView.as_view(), name='vendor-request-reject'),
    
    # Global Admin Dashboard Endpoints
    path('admin/stats/', store_views.AdminDashboardStatsView.as_view()),
    path('admin/vendors/', store_views.AdminVendorListCreateView.as_view()),
    path('admin/vendors/<int:vendor_id>/toggle/', store_views.AdminVendorToggleStatusView.as_view()),
    path('admin/categories/', store_views.AdminCategoryListCreateView.as_view()),
    path('admin/categories/<int:pk>/', store_views.AdminCategoryDetailView.as_view()),
    path('admin/products/', store_views.AdminProductListCreateView.as_view()),
    path('admin/products/<int:pk>/', store_views.AdminProductDetailUpdateDeleteView.as_view()),
    path('admin/upload-image/', store_views.AdminImageUploadView.as_view()),
    path('upload-image/', store_views.AdminImageUploadView.as_view()),
    path('admin/orders/', store_views.AdminOrderListView.as_view()),
    path('admin/orders/<str:order_oid>/status/', store_views.AdminOrderStatusUpdateView.as_view()),
    path('admin/payouts/', vendor_views.AdminPayoutListView.as_view()),
    path('admin/payouts/<int:pk>/status/', vendor_views.AdminPayoutStatusUpdateView.as_view()),
    path('admin/coupons/', store_views.AdminCouponListCreateView.as_view()),
    path('admin/coupons/<int:pk>/', store_views.AdminCouponDetailUpdateDeleteView.as_view()),
    path('admin/coupons/<int:pk>/toggle/', store_views.AdminCouponToggleStatusView.as_view()),

    # AI RAG & Vector Assistant Endpoints
    path('ai/chat/', store_views.AIChatAPIView.as_view(), name='ai-chat'),
    path('ai/sync/', store_views.AISyncVectorAPIView.as_view(), name='ai-sync'),
]