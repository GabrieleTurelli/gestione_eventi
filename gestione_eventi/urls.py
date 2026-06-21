from django.urls import path
from . import views

urlpatterns = [
    # AUTH
    path("me/", views.me, name="user_profile"),
    path("login/", views.login, name="login"),
    path("signin/", views.signin, name="signin"),
    path("edit_profile/", views.edit_profile, name="edit_profile"),

    # EVENTS
    path("", views.event_list, name="event_list"),
    path("events/<uuid:event_id>/", views.event_detail, name="event_detail"),
    path("events/<uuid:event_id>/book/", views.book_event, name="book_event"),
    path("events/<uuid:event_id>/unbook/", views.unbook_event, name="unbook_event"),


    # USER
    path("user/<uuid:user_id>/", views.user_detail, name="user_detail"),

    # ORGANIZATION
    path("org/create/", views.create_organization, name="create_organization"),

    path("org/<uuid:organization_id>/", views.organization_detail, name="organization_detail"),
    path("org/<uuid:organization_id>/edit/", views.edit_organization, name="org_edit_organization"),
    path("org/<uuid:organization_id>/dashboard/", views.organization_dashboard, name="organization_dashboard"),

    path("org/<uuid:organization_id>/members/add/", views.add_member, name="org_add_member"),
    path("org/<uuid:organization_id>/members/<uuid:membership_id>/role/", views.update_member_role, name="org_update_member_role"),
    path("org/<uuid:organization_id>/members/<uuid:membership_id>/remove/", views.remove_member, name="org_remove_member"),

    path("invitations/<uuid:invitation_id>/accept/", views.accept_invitation, name="accept_invitation"),
    path("invitations/<uuid:invitation_id>/reject/", views.reject_invitation, name="reject_invitation"),

    path("org/<uuid:organization_id>/events/create/", views.create_event, name="org_create_event"),
    path("org/<uuid:organization_id>/events/<uuid:event_id>/edit/", views.edit_event, name="org_edit_event"),
    path("org/<uuid:organization_id>/events/<uuid:event_id>/delete/", views.delete_event, name="org_delete_event"),

    path("org/<uuid:organization_id>/events/<uuid:event_id>/notes/add/", views.add_note, name="org_add_note"),
    path("org/<uuid:organization_id>/notes/<uuid:note_id>/delete/", views.delete_note, name="org_delete_note"),
]