## Tech Stack

We are developing a backend app using Pythoh + UV + FASTAPI and Pytest for testing.

The idea of this app is to be a demo of Twitter, the ability to write posts and like some of them, reply and quote other posts.
However, this app has educational purposes. The idea is to:

1. Develop an app focusing on the domain objects and their messages (Trying to follow Alan Kay's OOP Principes, specially the message oriented solutions one).
2. Isolate all repository logic since later we are going to implement 2 strategies for handling them (PostgreSQL and DynamoDB)
3. Show that it's not needed an ORM for making software work, and that by writing the database queries manually we can free the domain and design both the database and the entities in different ways.

## Project Structure.

The structure is defined in the ../diagrams/package_diagram.puml

- Domain layer will contain all the entities and value objets needed with domain layer exceptions.
- App layer will contain:
   - all the service class needed, since changes are low we can divide the services into 2 of them:
      - AuthService: the service that will handle: registration,login and authentication.
      - PostAppService: the service that will handle posts generation, likes, etc, basically business logic.
    - the interfaces needed for interacting with databases (Best to use a Repository Pattern over here)
- Infrastructure layer will contain all libraries that can change (except for FastAPI, Argon2ID [used in domain layer] and JWT [used in domain layer]).

## Testing.
