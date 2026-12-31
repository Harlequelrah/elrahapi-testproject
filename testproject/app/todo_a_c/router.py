from app.todo_a_c.cruds import todo_a_c_crud
from elrahapi.router.router_namespace import DefaultRoutesName
from elrahapi.router.router_provider import CustomRouterProvider

router_provider = CustomRouterProvider(
    prefix="/todo_a_cs",
    tags=["todo_a_c"],
    crud=todo_a_c_crud,
)

todo_a_c_router = router_provider.get_public_router(
    exclude_routes_name=[DefaultRoutesName.COUNT]
)
