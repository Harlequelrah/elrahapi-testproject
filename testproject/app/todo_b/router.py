from app.todo_b.cruds import todo_b_crud
from app.todo_a.cruds import todo_a_crud
from app.todo_c.cruds import todo_c_crud
from app.settings.database.relations import todo_b_c_association
from elrahapi.relationship.many_to_many_table import ManyToManyTableRelationship
from elrahapi.relationship.many_to_one import ManyToOneRelationship
from elrahapi.router.router_namespace import DefaultRoutesName
from elrahapi.router.router_provider import CustomRouterProvider

todo_a_relation = ManyToOneRelationship(
    relationship_name="todo_a",
    second_entity_crud=todo_a_crud,
    default_public_relation_routes_name=ManyToOneRelationship.RELATION_RULES,
)
todo_c_table_relation = ManyToManyTableRelationship(
    relationship_name="todo_cs",
    second_entity_crud=todo_c_crud,
    relationship_key1_name="todo_b_id",
    relationship_key2_name="todo_c_id",
    relation_table=todo_b_c_association,
    default_public_relation_routes_name=ManyToManyTableRelationship.RELATION_RULES,
)

router_provider = CustomRouterProvider(
    prefix="/todo_bs",
    tags=["todo_b"],
    crud=todo_b_crud,
    relations=[
        todo_a_relation,
        todo_c_table_relation,
    ],
)

todo_b_router = router_provider.get_public_router(
    exclude_routes_name=[DefaultRoutesName.COUNT]
)
