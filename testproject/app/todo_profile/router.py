from app.todo_profile.cruds import todo_profile_crud
from elrahapi.router.router_namespace import DefaultRoutesName
from elrahapi.router.router_provider import CustomRouterProvider

router_provider = CustomRouterProvider(
    prefix="/todo_profiles",
    tags=["todo_profile"],
    crud=todo_profile_crud,
)

todo_profile_router = router_provider.get_public_router(
    exclude_routes_name=[DefaultRoutesName.COUNT]
)
