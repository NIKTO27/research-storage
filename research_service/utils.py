"""Общие классы-примеси для представлений проекта."""


class DataMixin:
    """Рутинные операции классовых представлений.

    * title_page — заголовок страницы (вкладка браузера, переменная title);
    * paginate_by — число записей на странице для классов-списков;
    * get_mixin_context() — дополнение контекста (динамический заголовок
      и любые именованные значения).

    Примесь указывается первой в списке наследования, чтобы её атрибуты
    и get_context_data() находились раньше, чем у базового класса Django.
    """

    title_page = None
    paginate_by = 6

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.title_page:
            context.setdefault("title", self.title_page)
        return context

    def get_mixin_context(self, context, **kwargs):
        """Добавить в контекст заголовок и переданные значения."""
        if self.title_page:
            context["title"] = self.title_page
        context.update(kwargs)
        return context
