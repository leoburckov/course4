from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied


class OwnerRequiredMixin(LoginRequiredMixin):
    """Mixin для проверки, что пользователь - владелец объекта"""

    def get_queryset(self):
        """Фильтруем объекты по владельцу"""
        qs = super().get_queryset()
        if self.request.user.is_superuser or self.request.user.groups.filter(name='Менеджеры').exists():
            return qs
        return qs.filter(owner=self.request.user)

    def test_func(self):
        """Проверка прав доступа"""
        obj = self.get_object()
        if self.request.user.is_superuser:
            return True
        if self.request.user.groups.filter(name='Менеджеры').exists():
            return True
        return obj.owner == self.request.user


class ManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Mixin для проверки, что пользователь - менеджер"""

    def test_func(self):
        return self.request.user.groups.filter(name='Менеджеры').exists() or self.request.user.is_superuser
