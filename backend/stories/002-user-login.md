# 002 User Login

## Short description.

As an user
I want to login using my email and password.
So that I cant start posting and liking posts.


## Tech Description:
- Using argon2ID for validation basically.


## Acceptance criteria

### Scenario 1 (Successfull Login)

Given the already registered user:

| email | password | username |name| surname | country |
|-------|----------|----------|----|---------|---------|
|user@test.com|H4ckM3XS097**|userTest|John|Doe|USA|

When an user wants to login with the following Credentials:

| email | password|
|-------|---------|
|user@test.com|H4ckM3XS097**|

Then the system returns the session token.

### Scenario 2 (Invalid user)

Given the already registered user
| email | password | username |name| surname | country |
|-------|----------|----------|----|---------|---------|
|user@test.com|H4ckM3XS097**|userTest|John|Doe|USA|

When an user wants to login with the following Credentials:

| email | password|
|-------|---------|
|wrong@test.com|H4ckM3XS097**|

Then the systems returns "Invalid User or Password"


### Scenario 3 (Invalid password)

Given the already registered user:

| email | password | username |name| surname | country |
|-------|----------|----------|----|---------|---------|
|user@test.com|H4ckM3XS097**|userTest|John|Doe|USA|

When an user wants to login with the following Credentials:

| email | password|
|-------|---------|
|user@test.com|wrong|

Then the system returns "Invalid User or Password"




