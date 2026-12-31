from app.todo.cruds import todo_crud
from elrahapi.router.router_provider import CustomRouterProvider

router_provider = CustomRouterProvider(
    prefix="/todos",
    tags=["todos"],
    crud=todo_crud,
)

todo_router = router_provider.get_public_router()
