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