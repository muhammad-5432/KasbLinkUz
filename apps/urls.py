from django.urls import path

from apps.views.auth import LoginView, RegisterView
from apps.views.onboarding import (
    CustomerOnboardingView,
    OnboardingStatusView,
    PhoneSaveView,
    RoleSelectView,
    WorkerOnboardingView,
)
from apps.views.profiles import (
    ClientPublicProfileView,
    PortfolioView,
    ReviewListCreateView,
    WorkerOwnProfileView,
    WorkerPublicProfileView,
    WorkerServicesView,
)
from apps.views.feed import (
    JobPostDetailView,
    JobPostListCreateView,
    JobPostMyListView,
    JobServicesView,
    RegionDistrictsView,
    RegionListView,
    SavedWorkerDeleteView,
    SavedWorkerListCreateView,
    SectionJobsView,
    SectionListView,
    WorkerListView,
)

urlpatterns = [
    # Auth
    path('auth/register/', RegisterView.as_view()),
    path('auth/login/', LoginView.as_view()),

    # Onboarding
    path('onboarding/status/', OnboardingStatusView.as_view()),
    path('onboarding/role/', RoleSelectView.as_view()),
    path('onboarding/phone/', PhoneSaveView.as_view()),
    path('onboarding/customer/', CustomerOnboardingView.as_view()),
    path('onboarding/worker/', WorkerOnboardingView.as_view()),

    # Worker profil
    path('workers/<int:pk>/', WorkerPublicProfileView.as_view()),
    path('workers/me/', WorkerOwnProfileView.as_view()),
    path('workers/me/services/', WorkerServicesView.as_view()),
    path('workers/me/services/<int:pk>/', WorkerServicesView.as_view()),
    path('workers/me/portfolio/', PortfolioView.as_view()),
    path('workers/me/portfolio/<int:pk>/', PortfolioView.as_view()),

    # Sharhlar
    path('workers/<int:pk>/reviews/', ReviewListCreateView.as_view()),

    # Client profil — faqat worker, job post orqali
    path('clients/<int:pk>/', ClientPublicProfileView.as_view()),

    # Lookup — no auth required
    path('regions/', RegionListView.as_view()),
    path('regions/<int:pk>/districts/', RegionDistrictsView.as_view()),
    path('sections/', SectionListView.as_view()),
    path('sections/<int:pk>/jobs/', SectionJobsView.as_view()),
    path('jobs/<int:pk>/services/', JobServicesView.as_view()),

    # Workers list — filterable, paginated
    path('workers/', WorkerListView.as_view()),

    # Saved workers
    path('saved-workers/', SavedWorkerListCreateView.as_view()),
    path('saved-workers/<int:pk>/', SavedWorkerDeleteView.as_view()),

    # Job posts
    path('job-posts/', JobPostListCreateView.as_view()),
    path('job-posts/my/', JobPostMyListView.as_view()),
    path('job-posts/<int:pk>/', JobPostDetailView.as_view()),
]