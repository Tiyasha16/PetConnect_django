from django.urls import path
from .views import AdoptablePetsView, PetCreateView, PetRequestView, PetReportView, AdminStatsView, PendingRequestsView, approve_request, reject_request
from .views import AdoptionRequestView, AdminAdoptionRequestsView, UpdateAdoptionStatusView, MyAdoptionsView, MyPetsView, PetClaimView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("adoptable/", AdoptablePetsView.as_view(), name="adoptable-pets"),
    path("add/", PetCreateView.as_view(), name="pet-create"),
    path("request/", PetRequestView.as_view(), name="pet-request"),
    path("report/", PetReportView.as_view(), name="pet-report"),
    path("admin/stats/", AdminStatsView.as_view(), name="admin-stats"),
    path("admin/requests/pending/", PendingRequestsView.as_view(), name="pending_requests"),
    path("admin/requests/approve/<int:pk>/", approve_request, name="approve_request"),
    path("admin/requests/reject/<int:pk>/", reject_request, name="reject_request"),
     path("adopt/<int:pet_id>/", AdoptionRequestView.as_view(), name="request-adoption"),
     path("claim/<int:pet_id>/", PetClaimView.as_view(), name="request-adoption"),
    path("admin/adoptions/", AdminAdoptionRequestsView.as_view(), name="admin-adoptions"),
    path("admin/adoptions/<int:adoption_id>/", UpdateAdoptionStatusView.as_view(), name="update-adoption"),
    path("mypets/", MyPetsView.as_view(), name="my-adoptions")
    # path("request/<int:pk>/approve/", AdminRequestApprovalView.as_view(), name="approve-request"),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)