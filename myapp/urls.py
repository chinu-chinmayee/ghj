from django.contrib import admin
from django.urls import path,include
from myapp.views import home, user_login, user_logout, user_signup,generate_blog
from django.conf import settings
from django.conf.urls.static import static

# urlpatterns = [
#     path('admin/', admin.site.urls),

#     path('', home, name='home'),

#     path('login/', user_login, name='login'),
#     path('logout/', user_logout, name='logout'),
#     path('signup/', user_signup, name='signup'),
# ]

urlpatterns = [
    path('', home, name='home'),
    path('login/', user_login, name='login'),
    path('logout/', user_logout, name='logout'),
    path('signup/', user_signup, name='signup'),
    path('generate-blog',generate_blog,name='generate-blog'),
]

