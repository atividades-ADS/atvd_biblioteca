from django.shortcuts import render, get_object_or_404, redirect
from .models import *
from .forms import *
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.urls import reverse_lazy, reverse
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class listar_livros(LoginRequiredMixin, ListView):
    model = Livro
    template_name = "biblioteca/listar_livros.html"
    context_object_name = "livros"
    
    def get_queryset(self):
        return Livro.objects.order_by("titulo")
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_livros"] = Livro.objects.count()
        context["total_livros_disponivels"] = Livro.objects.filter(disponivel=True).count()
        return context

class author_details(LoginRequiredMixin, DetailView):
    model = Author
    template_name = "biblioteca/author_detail.html"

class author_create(LoginRequiredMixin, CreateView):
    model = Author
    fields = ["name", "nationality"]
    template_name = "biblioteca/author_create.html"
    
    def get_success_url(self):
        return reverse("details_author", kwargs={"pk": self.object.pk})

class livro_create_or_edit(LoginRequiredMixin, UserPassesTestMixin, CreateView, UpdateView):
    model = Livro
    form_class = LivroModelForm
    template_name = "biblioteca/forms_livros.html"

    def get_object(self, queryset=None):
        pk = self.kwargs.get("pk")
        return super().get_object(queryset) if pk else None

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        has_pk = bool(self.kwargs.get("pk"))
        context["page_intent"] = "Editar livro" if has_pk else "Criar livro"
        context["page_title"] = "Editar" if has_pk else "Criar"
        return context

    def get_success_url(self):
        author_id = self.kwargs.get("author_id")
        if author_id:
            return reverse("details_author", kwargs={"pk": author_id})
        return reverse("listar_livros")
    
    def form_valid(self, form):
        if not self.get_object():
            form.instance.registered_by = self.request.user
        return super().form_valid(form)
    
    def test_func(self):
        if self.get_object():
            return self.get_object().registered_by == self.request.user
        else:
            return True

class livro_delete(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Livro
    success_url = reverse_lazy("listar_livros")
    
    def test_func(self):
        return self.get_object().registered_by == self.request.user

class sobre(LoginRequiredMixin, TemplateView):
    template_name = "biblioteca/about.html"