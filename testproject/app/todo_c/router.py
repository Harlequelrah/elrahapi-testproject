from app.todo_c.cruds import todo_c_crud
from elrahapi.router.router_namespace import DefaultRoutesName
from elrahapi.router.router_provider import CustomRouterProvider

router_provider = CustomRouterProvider(
    prefix="/todo_cs",
    tags=["todo_c"],
    crud=todo_c_crud,
)

todo_c_router = router_provider.get_public_router(
    exclude_routes_name=[DefaultRoutesName.COUNT]
)
