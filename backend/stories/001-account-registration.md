# 001 - Account Registration


## Short Description

As a user. I want to create an account using:
- email, password, username,name, surname and country.
So I can like and write posts in the app.

## Technical Details.
- We will use Argon2ID for the password verification.
- We will use JWT for generating JWT tokens
- Read and try to follow ../diagrams/001-account-registration.puml
- You can follow the following sequence diagram ../diagrams/002-user-login.puml

## Acceptance Criteria

### Scenario 1 (Happy Path):
1. When the user wants to register the following data:

| email | password | username |name| surname | country |
|-------|----------|----------|----|---------|---------|
|user@test.com|H4ckM3XS097**|userTest|John|Doe|USA|

2. Then the registration is completed succesfully.

### Scenario 2 (Invalid Email):
1. When the user wants to register the following data:

| email | password | username |name| surname | country |
|-------|----------|----------|----|---------|---------|
|user-test.com|H4ckM3XS097**|userTest|John|Doe|USA|

2. Then the registration fails due to an invalid email.

### Scenario 3 (Missing data):
1. When the user wants to register with one of it's mandatory data missing (email, password, username, name, surname, country)
2. Then the registration fails due to missing information.

#### Scenario 4 (Already Registered Email)
1. Given that exists the following user

| email | password | username |name| surname | country |
|-------|----------|----------|----|---------|---------|
|user@test.com|H4ckM3XS097**|userTest|John|Doe|USA|

2. When a user wants to register with the follwing data:

| email | password | username |name| surname | country |
|-------|----------|----------|----|---------|---------|
|user@test.com|H4ckM3XS097**|newUser|Jane|Dolly|USA|

3. Then the registration fails because there is already a registered user.

#### Scenario 5 (Already registered username)

1. Given that exists the following user

| email | password | username |name| surname | country |
|-------|----------|----------|----|---------|---------|
|user@test.com|H4ckM3XS097**|userTest|John|Doe|USA|

2. When a user wants to register with the follwing data:

| email | password | username |name| surname | country |
|-------|----------|----------|----|---------|---------|
|jane.dolly@test.comcom|H4ckM3XS097**|userTest|Jane|Dolly|USA|

3. Then the registration fails because there is already a user registered with the username.
