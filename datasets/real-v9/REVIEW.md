# Cached-descriptor source review

Draft labels by Codex, frozen before v9 measurement. Independent review pending. Each ID is one head definition. Source links give inclusive line ranges. The snapshots also contain the fixtures and transitively called code.

## pybotb_registration

serialuart/pyBotB changes BotB.botbr_levels (registration).

[Change and parent](https://github.com/serialuart/pyBotB/commit/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75) · [Full Python snapshots](cases/pybotb_registration.json) · [Interpreter declarations](interpreter/pybotb_registration.json) · [License and tree](provenance/pybotb_registration.json)

```diff
--- base/pybotb/botb.py
+++ head/pybotb/botb.py
@@ -5,6 +5,7 @@
 import dataclasses
 from dataclasses import dataclass
 from datetime import date as dt_date, datetime
+from functools import cached_property
 from typing import (
     Any,
     Callable,
@@ -542,6 +543,17 @@
             self._botbr_search_noiter, query=query, max_items=max_items, offset=offset
         )

+    @cached_property
+    def botbr_levels(self) -> List[int]:
+        """
+        List of level-up steps for a BotBr, from level 0 to 34 (the maximum).
+
+        :api: /api/v1/botbr/levels
+        """
+        ret = self._s.get("https://battleofthebits.com/api/v1/botbr/levels")
+
+        return ret.json()
+
     def botbr_get_id_for_username(self, username: str) -> Union[int, None]:
         """
         Get the ID of a BotBr by their username.
--- base/tests/test_botb_api.py
+++ head/tests/test_botb_api.py
@@ -72,6 +72,8 @@
     assert ret[0].id == 70736

     # pyBotB convenience wrappers
+    assert botb.botbr_levels[0] == 0
+
     assert botb.botbr_get_id_for_username("uart") == 16333
     assert botb.botbr_load_for_username("uart") == botb.botbr_load(16333)

```

### Affected (1)

- `tests/test_botb_api.py::test_botb_api_botbr` — The added assertion reads botb.botbr_levels[0] on the fixture instance. A cold read calls the new getter and decodes the levels endpoint response. [base 18–109](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L18-L109) · [head 18–111](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L18-L111)

### Unaffected (11)

- `tests/test_botb_api.py::test_botb_api_battle` — The fixture constructs BotB with an app name. botb.battle_current, botb.battle_list, botb.battle_list_by_date, botb.battle_list_by_month, botb.battle_load, botb.battle_random operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 112–148](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L112-L148) · [head 114–150](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L114-L150)
- `tests/test_botb_api.py::test_botb_api_botbr_stats` — The fixture constructs BotB with an app name. botb.botbr_stats_by_botbr_id, botb.botbr_stats_days_back, botb.botbr_stats_random operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 434–450](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L434-L450) · [head 436–452](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L436-L452)
- `tests/test_botb_api.py::test_botb_api_daily_stats` — The fixture constructs BotB with an app name. botb.daily_stats_list, botb.daily_stats_load, botb.daily_stats_random operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 411–431](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L411-L431) · [head 413–433](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L413-L433)
- `tests/test_botb_api.py::test_botb_api_entry` — The fixture constructs BotB with an app name. botb.entry_get_favorites, botb.entry_get_playlist_ids, botb.entry_get_playlists, botb.entry_get_tags, botb.entry_list, botb.entry_load, botb.entry_random operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 151–226](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L151-L226) · [head 153–228](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L153-L228)
- `tests/test_botb_api.py::test_botb_api_favorite` — The fixture constructs BotB with an app name. botb.favorite_list, botb.favorite_load, botb.favorite_random operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 229–254](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L229-L254) · [head 231–256](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L231-L256)
- `tests/test_botb_api.py::test_botb_api_group_thread` — The fixture constructs BotB with an app name. botb.group_thread_list, botb.group_thread_load, botb.group_thread_random, botb.group_thread_search operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 257–284](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L257-L284) · [head 259–286](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L259-L286)
- `tests/test_botb_api.py::test_botb_api_lyceum_article` — The fixture constructs BotB with an app name. botb.lyceum_article_list, botb.lyceum_article_load, botb.lyceum_article_random, botb.lyceum_article_search operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 287–314](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L287-L314) · [head 289–316](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L289-L316)
- `tests/test_botb_api.py::test_botb_api_misc` — The fixture constructs BotB with an app name. botb.firki_interpret, botb.spriteshit_version operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 453–459](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L453-L459) · [head 455–461](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L455-L461)
- `tests/test_botb_api.py::test_botb_api_palette` — The fixture constructs BotB with an app name. botb.palette_current_default, botb.palette_list, botb.palette_load, botb.palette_random operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 317–347](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L317-L347) · [head 319–349](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L319-L349)
- `tests/test_botb_api.py::test_botb_api_playlist` — The fixture constructs BotB with an app name. botb.playlist_get_entries, botb.playlist_get_entry_ids, botb.playlist_list, botb.playlist_load, botb.playlist_random operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 350–376](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L350-L376) · [head 352–378](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L352-L378)
- `tests/test_botb_api.py::test_botb_api_tag` — The fixture constructs BotB with an app name. botb.tag_cloud_by_substring, botb.tag_list, botb.tag_load, botb.tag_random operate on separate endpoints. No call reads botbr_levels or iterates object attributes; the fixture does not warm the descriptor. [base 379–408](https://github.com/serialuart/pyBotB/blob/0c3344ce89cc1616f6bdcaeed4c3d0befba9a847/tests/test_botb_api.py#L379-L408) · [head 381–410](https://github.com/serialuart/pyBotB/blob/a69a3268c6b60e1c8b5bd87af7ef62b926ed2e75/tests/test_botb_api.py#L381-L410)

### Uncertain (0)


## any_auth_registration

allen2c/any-auth changes BackendClient.role_assignments (registration).

[Change and parent](https://github.com/allen2c/any-auth/commit/497167062e16354864c67ad044d7d5b17cf9a476) · [Full Python snapshots](cases/any_auth_registration.json) · [Interpreter declarations](interpreter/any_auth_registration.json) · [License and tree](provenance/any_auth_registration.json)

```diff
--- base/any_auth/backend/_client.py
+++ head/any_auth/backend/_client.py
@@ -206,6 +206,12 @@
         return Roles(self)

     @cached_property
+    def role_assignments(self):
+        from any_auth.backend.role_assignments import RoleAssignments
+
+        return RoleAssignments(self)
+
+    @cached_property
     def resources(self):
         from any_auth.backend.resources import Resources

--- base/any_auth/backend/role_assignments.py
+++ head/any_auth/backend/role_assignments.py
@@ -0,0 +1,70 @@
+import logging
+import typing
+
+import pymongo
+import pymongo.collection
+import pymongo.database
+
+from any_auth.types.role_assignment import RoleAssignment, RoleAssignmentCreate
+
+if typing.TYPE_CHECKING:
+    from any_auth.backend._client import BackendClient
+
+logger = logging.getLogger(__name__)
+
+
+class RoleAssignments:
+    def __init__(self, client):
+        self._client: typing.Final["BackendClient"] = client
+        self.collection_name: typing.Final[typing.Text] = (
+            self._client.settings.collection_role_assignments
+        )
+        self.collection: typing.Final[pymongo.collection.Collection] = (
+            self._client.database[self.collection_name]
+        )
+
+    def create(self, role_assignment_create: RoleAssignmentCreate) -> RoleAssignment:
+        role_assignment = role_assignment_create.to_role_assignment()
+        result = self.collection.insert_one(role_assignment.to_doc())
+        role_assignment._id = str(result.inserted_id)
+        return role_assignment
+
+    def retrieve(
+        self,
+        id: typing.Text,
+    ) -> typing.Optional[RoleAssignment]:
+        role_assignment_data = self.collection.find_one({"id": id})
+        if role_assignment_data:
+            role_assignment = RoleAssignment.model_validate(role_assignment_data)
+            role_assignment._id = str(role_assignment_data["_id"])
+            return role_assignment
+        return None
+
+    def retrieve_by_user_id(
+        self,
+        *,
+        user_id: typing.Text,
+        project_id: typing.Text,
+        resource_id: typing.Text | None = None,
+    ) -> typing.List[RoleAssignment]:
+        query = {"user_id": user_id, "project_id": project_id}
+        if resource_id:
+            query["resource_id"] = resource_id
+        _docs = list(self.collection.find(query))
+        return [RoleAssignment.model_validate(doc) for doc in _docs]
+
+    def assign_role(
+        self,
+        user_id: typing.Text,
+        role_id: typing.Text,
+        project_id: typing.Text,
+        resource_id: typing.Text | None = None,
+    ) -> RoleAssignment:
+        assignment_create = RoleAssignmentCreate(
+            user_id=user_id,
+            role_id=role_id,
+            project_id=project_id,
+            resource_id=resource_id,
+        )
+        assignment = self.create(assignment_create)
+        return assignment
--- base/any_auth/backend/roles.py
+++ head/any_auth/backend/roles.py
@@ -5,8 +5,7 @@
 import pymongo.collection
 import pymongo.database

-from any_auth.types.role import Role
-from any_auth.types.role_assignment import RoleAssignment
+from any_auth.types.role import Role, RoleCreate

 if typing.TYPE_CHECKING:
     from any_auth.backend._client import BackendClient
@@ -17,77 +16,42 @@
 class Roles:
     def __init__(self, client):
         self._client: typing.Final["BackendClient"] = client
-        self.roles_collection_name: typing.Final[typing.Text] = (
+        self.collection_name: typing.Final[typing.Text] = (
             self._client.settings.collection_roles
         )
-        self.roles_collection: typing.Final[pymongo.collection.Collection] = (
-            self._client.database[self.roles_collection_name]
+        self.collection: typing.Final[pymongo.collection.Collection] = (
+            self._client.database[self.collection_name]
         )
-        self.role_assignments_collection_name: typing.Final[typing.Text] = (
-            self._client.settings.collection_role_assignments
-        )
-        self.role_assignments_collection: typing.Final[
-            pymongo.collection.Collection
-        ] = self._client.database[self.role_assignments_collection_name]

-    def create_role(self, role: Role) -> Role:
-        self.roles_collection.insert_one(role.to_doc())
+    def create(self, role_create: RoleCreate) -> Role:
+        role = role_create.to_role()
+        result = self.collection.insert_one(role.to_doc())
+        role._id = str(result.inserted_id)
         return role

-    def create_user_role_assignment(
-        self,
-        user_id: typing.Text,
-        role_id: typing.Text,
-        project_id: typing.Text,
-        resource_id: typing.Text | None = None,
-    ) -> RoleAssignment:
-        assignment = RoleAssignment(
-            user_id=user_id,
-            role_id=role_id,
-            project_id=project_id,
-            resource_id=resource_id,
-        )
-        assignment = self.assign_role(assignment)
-        return assignment
-
-    def assign_role(self, assignment: RoleAssignment) -> RoleAssignment:
-        result = self.role_assignments_collection.insert_one(assignment.to_doc())
-        assignment._id = str(result.inserted_id)
-        return assignment
-
-    def get_role(self, role_id: typing.Text) -> typing.Optional[Role]:
-        role_data = self.roles_collection.find_one({"id": role_id})
+    def retrieve(self, id: typing.Text) -> typing.Optional[Role]:
+        role_data = self.collection.find_one({"id": id})
         if role_data:
             role = Role.model_validate(role_data)
             role._id = str(role_data["_id"])
             return role
         return None

-    def get_roles(self, role_ids: typing.List[typing.Text]) -> typing.List[Role]:
-        if not role_ids:
+    def retrieve_by_ids(self, ids: typing.List[typing.Text]) -> typing.List[Role]:
+        if not ids:
             logger.warning("No role IDs provided")
             return []
-        roles = list(self.roles_collection.find({"id": {"$in": role_ids}}))
+        roles = list(self.collection.find({"id": {"$in": ids}}))
         return [Role.model_validate(role) for role in roles]

-    def get_user_role_assignments(
-        self,
-        user_id: typing.Text,
-        project_id: typing.Text,
-        resource_id: typing.Text | None = None,
-    ) -> typing.List[RoleAssignment]:
-        query = {"user_id": user_id, "project_id": project_id}
-        if resource_id:
-            query["resource_id"] = resource_id
-        _docs = list(self.role_assignments_collection.find(query))
-        return [RoleAssignment.model_validate(doc) for doc in _docs]
-
-    def get_user_roles(
+    def retrieve_by_user_id(
         self,
         user_id: typing.Text,
         project_id: typing.Text,
         resource_id: typing.Text | None = None,
     ) -> typing.List[Role]:
-        assignments = self.get_user_role_assignments(user_id, project_id, resource_id)
-        roles = self.get_roles([assignment.role_id for assignment in assignments])
+        assignments = self._client.role_assignments.retrieve_by_user_id(
+            user_id=user_id, project_id=project_id, resource_id=resource_id
+        )
+        roles = self.retrieve_by_ids([assignment.role_id for assignment in assignments])
         return roles
--- base/any_auth/types/role.py
+++ head/any_auth/types/role.py
@@ -72,6 +72,19 @@
         return json.loads(self.model_dump_json())


+class RoleCreate(Role):
+    name: typing.Text
+    permissions: typing.List[Permission] = pydantic.Field(default_factory=list)
+    description: typing.Text | None = pydantic.Field(default=None)
+
+    def to_role(self) -> Role:
+        return Role(
+            name=self.name,
+            permissions=self.permissions,
+            description=self.description,
+        )
+
+
 PLATFORM_CREATOR_ROLE: typing.Final = Role(
     name="PlatformCreator",
     permissions=[
--- base/any_auth/types/role_assignment.py
+++ head/any_auth/types/role_assignment.py
@@ -18,3 +18,18 @@

     def to_doc(self) -> typing.Dict[typing.Text, typing.Any]:
         return json.loads(self.model_dump_json())
+
+
+class RoleAssignmentCreate(RoleAssignment):
+    user_id: typing.Text
+    role_id: typing.Text
+    project_id: typing.Text
+    resource_id: typing.Text | None = None
+
+    def to_role_assignment(self) -> RoleAssignment:
+        return RoleAssignment(
+            user_id=self.user_id,
+            role_id=self.role_id,
+            project_id=self.project_id,
+            resource_id=self.resource_id,
+        )
```

### Affected (0)


### Unaffected (7)

- `tests/backend.py/test_organizations.py::test_organizations_create` — The backend fixture constructs a client and visits database, then the test accesses the organizations descriptor. Its local import and CRUD/index implementation bypass both role modules and the new role_assignments getter. [base 22–40](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_organizations.py#L22-L40) · [head 22–40](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_organizations.py#L22-L40)
- `tests/backend.py/test_organizations.py::test_organizations_disable` — The backend fixture constructs a client and visits database, then the test accesses the organizations descriptor. Its local import and CRUD/index implementation bypass both role modules and the new role_assignments getter. [base 98–116](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_organizations.py#L98-L116) · [head 98–116](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_organizations.py#L98-L116)
- `tests/backend.py/test_organizations.py::test_organizations_get` — The backend fixture constructs a client and visits database, then the test accesses the organizations descriptor. Its local import and CRUD/index implementation bypass both role modules and the new role_assignments getter. [base 43–72](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_organizations.py#L43-L72) · [head 43–72](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_organizations.py#L43-L72)
- `tests/backend.py/test_organizations.py::test_organizations_indexes` — The backend fixture constructs a client and visits database, then the test accesses the organizations descriptor. Its local import and CRUD/index implementation bypass both role modules and the new role_assignments getter. [base 16–19](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_organizations.py#L16-L19) · [head 16–19](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_organizations.py#L16-L19)
- `tests/backend.py/test_organizations.py::test_organizations_update` — The backend fixture constructs a client and visits database, then the test accesses the organizations descriptor. Its local import and CRUD/index implementation bypass both role modules and the new role_assignments getter. [base 75–95](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_organizations.py#L75-L95) · [head 75–95](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_organizations.py#L75-L95)
- `tests/test_init.py::test_init` — The body is pass; the environment fixture constructs Settings and checks test mode without importing the backend client or role models. [base 1–2](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/test_init.py#L1-L2) · [head 1–2](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/test_init.py#L1-L2)
- `tests/utils/test_auth.py::test_is_valid_password` — The literal password rows exercise the standalone password predicate; the autouse environment fixture only sets environment variables. [base 6–23](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/utils/test_auth.py#L6-L23) · [head 6–23](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/utils/test_auth.py#L6-L23)

### Uncertain (9)

- `tests/backend.py/test_projects.py::test_projects_create` — The projects test module imports UserInDB, which imports RoleAssignment. The added RoleAssignmentCreate subclass is constructed there by the external Pydantic metaclass during collection. Neither the fixture nor the test reads the new backend getter, but class-initialization effects are unresolved. [base 61–90](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_projects.py#L61-L90) · [head 61–90](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_projects.py#L61-L90)
- `tests/backend.py/test_projects.py::test_projects_disable` — The projects test module imports UserInDB, which imports RoleAssignment. The added RoleAssignmentCreate subclass is constructed there by the external Pydantic metaclass during collection. Neither the fixture nor the test reads the new backend getter, but class-initialization effects are unresolved. [base 155–178](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_projects.py#L155-L178) · [head 155–178](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_projects.py#L155-L178)
- `tests/backend.py/test_projects.py::test_projects_get` — The projects test module imports UserInDB, which imports RoleAssignment. The added RoleAssignmentCreate subclass is constructed there by the external Pydantic metaclass during collection. Neither the fixture nor the test reads the new backend getter, but class-initialization effects are unresolved. [base 93–125](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_projects.py#L93-L125) · [head 93–125](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_projects.py#L93-L125)
- `tests/backend.py/test_projects.py::test_projects_update` — The projects test module imports UserInDB, which imports RoleAssignment. The added RoleAssignmentCreate subclass is constructed there by the external Pydantic metaclass during collection. Neither the fixture nor the test reads the new backend getter, but class-initialization effects are unresolved. [base 128–152](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_projects.py#L128-L152) · [head 128–152](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_projects.py#L128-L152)
- `tests/backend.py/test_users.py::test_users_create` — The users test module imports UserInDB, which imports RoleAssignment. The added RoleAssignmentCreate subclass is constructed there by the external Pydantic metaclass during collection. Neither the fixture nor the test reads the new backend getter, but class-initialization effects are unresolved. [base 18–37](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_users.py#L18-L37) · [head 18–37](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_users.py#L18-L37)
- `tests/backend.py/test_users.py::test_users_disable` — The users test module imports UserInDB, which imports RoleAssignment. The added RoleAssignmentCreate subclass is constructed there by the external Pydantic metaclass during collection. Neither the fixture nor the test reads the new backend getter, but class-initialization effects are unresolved. [base 90–104](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_users.py#L90-L104) · [head 90–104](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_users.py#L90-L104)
- `tests/backend.py/test_users.py::test_users_get` — The users test module imports UserInDB, which imports RoleAssignment. The added RoleAssignmentCreate subclass is constructed there by the external Pydantic metaclass during collection. Neither the fixture nor the test reads the new backend getter, but class-initialization effects are unresolved. [base 40–68](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_users.py#L40-L68) · [head 40–68](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_users.py#L40-L68)
- `tests/backend.py/test_users.py::test_users_indexes` — The users test module imports UserInDB, which imports RoleAssignment. The added RoleAssignmentCreate subclass is constructed there by the external Pydantic metaclass during collection. Neither the fixture nor the test reads the new backend getter, but class-initialization effects are unresolved. [base 12–15](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_users.py#L12-L15) · [head 12–15](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_users.py#L12-L15)
- `tests/backend.py/test_users.py::test_users_update` — The users test module imports UserInDB, which imports RoleAssignment. The added RoleAssignmentCreate subclass is constructed there by the external Pydantic metaclass during collection. Neither the fixture nor the test reads the new backend getter, but class-initialization effects are unresolved. [base 71–87](https://github.com/allen2c/any-auth/blob/883cebffe77cccbcc7fbcb57b2b5963dbc642c88/tests/backend.py/test_users.py#L71-L87) · [head 71–87](https://github.com/allen2c/any-auth/blob/497167062e16354864c67ad044d7d5b17cf9a476/tests/backend.py/test_users.py#L71-L87)

## django_stubs_getter

typeddjango/django-stubs changes NewSemanalDjangoPlugin.manager_and_queryset_method_hooks (getter-body).

[Change and parent](https://github.com/typeddjango/django-stubs/commit/b7f43dd272d03d232d1c79669d54fa56ec155c60) · [Full Python snapshots](cases/django_stubs_getter.json) · [Interpreter declarations](interpreter/django_stubs_getter.json) · [License and tree](provenance/django_stubs_getter.json)

```diff
--- base/mypy_django_plugin/main.py
+++ head/mypy_django_plugin/main.py
@@ -169,6 +169,7 @@
             "values_list": partial(
                 querysets.extract_proper_type_queryset_values_list, django_context=self.django_context
             ),
+            "alias": partial(querysets.extract_proper_type_queryset_annotate, django_context=self.django_context),
             "annotate": partial(querysets.extract_proper_type_queryset_annotate, django_context=self.django_context),
             "create": partial(init_create.redefine_and_typecheck_model_create, django_context=self.django_context),
             "filter": typecheck_filtering_method,
```

### Affected (0)


### Unaffected (13)

- `ext/tests/test_aliases.py::test_extends_values_queryset` — Defines a ValuesQuerySet subclass at runtime. No mypy invocation, manager dispatch or access to the method-hook dictionary occurs. [base 6–8](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/ext/tests/test_aliases.py#L6-L8) · [head 6–8](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/ext/tests/test_aliases.py#L6-L8)
- `ext/tests/test_monkeypatching.py::test_mypy_builtins_not_patched_globally` — make_generic_classes installs runtime generic behavior in the extension and registers cleanup. Its checks use class subscripting or builtins, bypassing NewSemanalDjangoPlugin.get_method_hook. [base 113–124](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/ext/tests/test_monkeypatching.py#L113-L124) · [head 113–124](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/ext/tests/test_monkeypatching.py#L113-L124)
- `ext/tests/test_monkeypatching.py::test_mypy_builtins_patched` — make_generic_classes installs runtime generic behavior in the extension and registers cleanup. Its checks use class subscripting or builtins, bypassing NewSemanalDjangoPlugin.get_method_hook. [base 127–134](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/ext/tests/test_monkeypatching.py#L127-L134) · [head 127–134](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/ext/tests/test_monkeypatching.py#L127-L134)
- `ext/tests/test_monkeypatching.py::test_patched_extra_classes_generics` — make_generic_classes installs runtime generic behavior in the extension and registers cleanup. Its checks use class subscripting or builtins, bypassing NewSemanalDjangoPlugin.get_method_hook. [base 74–87](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/ext/tests/test_monkeypatching.py#L74-L87) · [head 74–87](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/ext/tests/test_monkeypatching.py#L74-L87)
- `ext/tests/test_monkeypatching.py::test_patched_generics` — make_generic_classes installs runtime generic behavior in the extension and registers cleanup. Its checks use class subscripting or builtins, bypassing NewSemanalDjangoPlugin.get_method_hook. [base 62–71](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/ext/tests/test_monkeypatching.py#L62-L71) · [head 62–71](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/ext/tests/test_monkeypatching.py#L62-L71)
- `ext/tests/test_monkeypatching.py::test_patched_version_specific` — make_generic_classes installs runtime generic behavior in the extension and registers cleanup. Its checks use class subscripting or builtins, bypassing NewSemanalDjangoPlugin.get_method_hook. [base 90–110](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/ext/tests/test_monkeypatching.py#L90-L110) · [head 90–110](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/ext/tests/test_monkeypatching.py#L90-L110)
- `tests/test_error_handling.py::test_correct_configuration` — Constructs DjangoPluginConfig directly for a settings/error assertion. The config submodule does not instantiate the mypy plugin or request a manager/queryset method hook. [base 164–179](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/tests/test_error_handling.py#L164-L179) · [head 164–179](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/tests/test_error_handling.py#L164-L179)
- `tests/test_error_handling.py::test_correct_configuration_with_django_setting_from_env` — Constructs DjangoPluginConfig directly for a settings/error assertion. The config submodule does not instantiate the mypy plugin or request a manager/queryset method hook. [base 199–216](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/tests/test_error_handling.py#L199-L216) · [head 199–216](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/tests/test_error_handling.py#L199-L216)
- `tests/test_error_handling.py::test_correct_toml_configuration` — Constructs DjangoPluginConfig directly for a settings/error assertion. The config submodule does not instantiate the mypy plugin or request a manager/queryset method hook. [base 148–161](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/tests/test_error_handling.py#L148-L161) · [head 148–161](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/tests/test_error_handling.py#L148-L161)
- `tests/test_error_handling.py::test_correct_toml_configuration_with_django_setting_from_env` — Constructs DjangoPluginConfig directly for a settings/error assertion. The config submodule does not instantiate the mypy plugin or request a manager/queryset method hook. [base 182–196](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/tests/test_error_handling.py#L182-L196) · [head 182–196](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/tests/test_error_handling.py#L182-L196)
- `tests/test_error_handling.py::test_handles_filename` — Constructs DjangoPluginConfig directly for a settings/error assertion. The config submodule does not instantiate the mypy plugin or request a manager/queryset method hook. [base 79–92](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/tests/test_error_handling.py#L79-L92) · [head 79–92](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/tests/test_error_handling.py#L79-L92)
- `tests/test_error_handling.py::test_misconfiguration_handling` — Constructs DjangoPluginConfig directly for a settings/error assertion. The config submodule does not instantiate the mypy plugin or request a manager/queryset method hook. [base 41–76](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/tests/test_error_handling.py#L41-L76) · [head 41–76](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/tests/test_error_handling.py#L41-L76)
- `tests/test_error_handling.py::test_toml_misconfiguration_handling` — Constructs DjangoPluginConfig directly for a settings/error assertion. The config submodule does not instantiate the mypy plugin or request a manager/queryset method hook. [base 95–145](https://github.com/typeddjango/django-stubs/blob/4dc5e5c8de58881846fd4494effa9330bc3db1dd/tests/test_error_handling.py#L95-L145) · [head 95–145](https://github.com/typeddjango/django-stubs/blob/b7f43dd272d03d232d1c79669d54fa56ec155c60/tests/test_error_handling.py#L95-L145)

### Uncertain (0)


## rnapolis_py_getter

tzok/rnapolis-py changes Residue3D.chi_class (getter-body).

[Change and parent](https://github.com/tzok/rnapolis-py/commit/beaea941367113f1e4f779480f068311a82b0ad7) · [Full Python snapshots](cases/rnapolis_py_getter.json) · [Interpreter declarations](interpreter/rnapolis_py_getter.json) · [License and tree](provenance/rnapolis_py_getter.json)

```diff
--- base/src/rnapolis/tertiary.py
+++ head/src/rnapolis/tertiary.py
@@ -151,13 +151,15 @@
             return self.__chi_pyrimidine()
         return torsion

-    # TODO: the ranges could be modified to match Saenger
     @cached_property
     def chi_class(self) -> Optional[GlycosidicBond]:
         if math.isnan(self.chi):
             return None
-        if -math.pi / 2 < self.chi < math.pi / 2:
+        # syn is between -30 and 120 degress
+        # this complies with Neidle "Principles of Nucleic Acid Structure" and with own research
+        if math.radians(-30) < self.chi < math.radians(120):
             return GlycosidicBond.syn
+        # the rest is anti
         return GlycosidicBond.anti

     @cached_property
```

### Affected (0)


### Unaffected (24)

- `tests/test_bugfixes.py::test_1DFU` — Parses the fixture and checks mapped residue or interaction data. The captured construction, lookup and mapping paths do not read chi_class. [base 17–30](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_bugfixes.py#L17-L30) · [head 17–30](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_bugfixes.py#L17-L30)
- `tests/test_bugfixes.py::test_1E7K` — Parses the fixture and checks mapped residue or interaction data. The captured construction, lookup and mapping paths do not read chi_class. [base 8–13](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_bugfixes.py#L8-L13) · [head 8–13](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_bugfixes.py#L8-L13)
- `tests/test_bugfixes.py::test_1HMH` — Parses the fixture and checks mapped residue or interaction data. The captured construction, lookup and mapping paths do not read chi_class. [base 43–48](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_bugfixes.py#L43-L48) · [head 43–48](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_bugfixes.py#L43-L48)
- `tests/test_bugfixes.py::test_4WTI` — Parses the fixture and checks mapped residue or interaction data. The captured construction, lookup and mapping paths do not read chi_class. [base 34–39](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_bugfixes.py#L34-L39) · [head 34–39](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_bugfixes.py#L34-L39)
- `tests/test_bugfixes.py::test_6INQ` — Parses the fixture and checks mapped residue or interaction data. The captured construction, lookup and mapping paths do not read chi_class. [base 52–58](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_bugfixes.py#L52-L58) · [head 52–58](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_bugfixes.py#L52-L58)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_base_pair` — The generated object in test_rnapdbee_adapters_api_compliance_base_pair is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 44–50](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L44-L50) · [head 44–50](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L44-L50)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_base_phosphate` — The generated object in test_rnapdbee_adapters_api_compliance_base_phosphate is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 66–68](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L66-L68) · [head 66–68](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L66-L68)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_base_ribose` — The generated object in test_rnapdbee_adapters_api_compliance_base_ribose is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 61–63](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L61-L63) · [head 61–63](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L61-L63)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_interaction` — The generated object in test_rnapdbee_adapters_api_compliance_interaction is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 39–41](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L39-L41) · [head 39–41](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L39-L41)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_other` — The generated object in test_rnapdbee_adapters_api_compliance_other is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 71–73](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L71-L73) · [head 71–73](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L71-L73)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_residue` — The generated object in test_rnapdbee_adapters_api_compliance_residue is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 27–36](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L27-L36) · [head 27–36](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L27-L36)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_residue_auth` — The generated object in test_rnapdbee_adapters_api_compliance_residue_auth is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 22–24](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L22-L24) · [head 22–24](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L22-L24)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_residue_label` — The generated object in test_rnapdbee_adapters_api_compliance_residue_label is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 17–19](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L17-L19) · [head 17–19](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L17-L19)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_stacking` — The generated object in test_rnapdbee_adapters_api_compliance_stacking is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 53–58](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L53-L58) · [head 53–58](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L53-L58)
- `tests/test_common.py::test_rnapdbee_adapters_api_compliance_structure2d` — The generated object in test_rnapdbee_adapters_api_compliance_structure2d is a common-module data type; the assertions inspect its field keys or its enum properties. The test does not request Residue3D.chi_class. [base 76–84](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_common.py#L76-L84) · [head 76–84](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_common.py#L76-L84)
- `tests/test_metareader.py::test_list_metadata` — Reads CIF metadata categories from a file handle without constructing the residue classifier. [base 5–28](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_metareader.py#L5-L28) · [head 5–28](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_metareader.py#L5-L28)
- `tests/test_metareader.py::test_read_metadata` — Reads CIF metadata categories from a file handle without constructing the residue classifier. [base 31–39](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_metareader.py#L31-L39) · [head 31–39](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_metareader.py#L31-L39)
- `tests/test_parser.py::test_nucleic_acid_only` — Filters parsed residues and checks list lengths. Source reads for nucleic_acid_only do not access chi_class. [base 4–11](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_parser.py#L4-L11) · [head 4–11](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_parser.py#L4-L11)
- `tests/test_quadruplexes.py::test_1JJP` — Builds a secondary-structure mapping and checks base-pair/stack membership on looked-up residues. Dataclass equality and hash use declared identity fields; the cached getter is not a field or consulted by these paths. [base 102–170](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_quadruplexes.py#L102-L170) · [head 102–170](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_quadruplexes.py#L102-L170)
- `tests/test_quadruplexes.py::test_2HY9` — Builds a secondary-structure mapping and checks base-pair/stack membership on looked-up residues. Dataclass equality and hash use declared identity fields; the cached getter is not a field or consulted by these paths. [base 8–55](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_quadruplexes.py#L8-L55) · [head 8–55](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_quadruplexes.py#L8-L55)
- `tests/test_quadruplexes.py::test_6FC9` — Builds a secondary-structure mapping and checks base-pair/stack membership on looked-up residues. Dataclass equality and hash use declared identity fields; the cached getter is not a field or consulted by these paths. [base 174–244](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_quadruplexes.py#L174-L244) · [head 174–244](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_quadruplexes.py#L174-L244)
- `tests/test_quadruplexes.py::test_6RS3` — Builds a secondary-structure mapping and checks base-pair/stack membership on looked-up residues. Dataclass equality and hash use declared identity fields; the cached getter is not a field or consulted by these paths. [base 59–98](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_quadruplexes.py#L59-L98) · [head 59–98](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_quadruplexes.py#L59-L98)
- `tests/test_quadruplexes.py::test_UGG_md` — Builds a secondary-structure mapping and checks base-pair/stack membership on looked-up residues. Dataclass equality and hash use declared identity fields; the cached getter is not a field or consulted by these paths. [base 248–350](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_quadruplexes.py#L248-L350) · [head 248–350](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_quadruplexes.py#L248-L350)
- `tests/test_tertiary.py::test_torsion_angle` — Constructs four atoms and calls torsion_angle directly; no Residue3D or cached getter is involved. [base 6–13](https://github.com/tzok/rnapolis-py/blob/7e200317ae3fd3ea50ac192e17f86117d7e2ef61/tests/test_tertiary.py#L6-L13) · [head 6–13](https://github.com/tzok/rnapolis-py/blob/beaea941367113f1e4f779480f068311a82b0ad7/tests/test_tertiary.py#L6-L13)

### Uncertain (0)
