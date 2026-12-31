from app.todo_a.cruds import todo_a_crud
from app.todo_a.schemas import TodoACustomResponseModel
from app.todo_a_c.cruds import todo_a_c_crud
from app.todo_b.cruds import todo_b_crud
from app.todo_c.cruds import todo_c_crud
from app.todo_profile.cruds import todo_profile_crud
from elrahapi.relationship.many_to_many_class import ManyToManyClassRelationship
from elrahapi.relationship.one_to_many import OneToManyRelationship
from elrahapi.relationship.one_to_one import OneToOneRelationship
from elrahapi.router.route_additional_config import ResponseModelConfig
from elrahapi.router.router_namespace import DefaultRoutesName
from elrahapi.router.router_provider import CustomRouterProvider

todo_profile_relation = OneToOneRelationship(
    relationship_name="profile",
    second_entity_crud=todo_profile_crud,
    default_public_relation_routes_name=OneToOneRelationship.RELATION_RULES,
)
todo_b_relation = OneToManyRelationship(
    relationship_name="todos",
    second_entity_crud=todo_b_crud,
    default_public_relation_routes_name=OneToManyRelationship.RELATION_RULES,
)
todo_c_class_relation = ManyToManyClassRelationship(
    relationship_name="todo_cs",
    second_entity_crud=todo_c_crud,
    relationship_crud=todo_a_c_crud,
    relationship_key1_name="todo_a_id",
    relationship_key2_name="todo_c_id",
    default_public_relation_routes_name=ManyToManyClassRelationship.RELATION_RULES,
)

router_provider = CustomRouterProvider(
    prefix="/todo_as",
    tags=["todo_a"],
    crud=todo_a_crud,
    relations=[
        todo_profile_relation,
        todo_b_relation,
        todo_c_class_relation,
    ],
)

todo_a_router = router_provider.get_public_router(
    exclude_routes_name=[DefaultRoutesName.COUNT],
    response_model_configs=[
        ResponseModelConfig(
            route_name=DefaultRoutesName.READ_ONE,
            response_model=TodoACustomResponseModel,
        ),
        ResponseModelConfig(
            route_name=DefaultRoutesName.READ_ALL,
            read_with_relations=True,
        ),
    ],
)
