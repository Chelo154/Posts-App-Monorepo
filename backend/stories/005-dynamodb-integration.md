# 005: DynamoDB integration

## Short description

As a developer I want to integrate DynamoDB so I can show different database storage strategies.

## Table definition.

The table defition will be simple:

### UserT

The user table will work like this:
- Primary key can be either an email or a username.
- If it's account related sort key should be u#account
- If it's user related sort key should be u#details
- All the information of the user and account will be stored as a Json File.


### PostT

The posts table will have this:
- Primary key will be the user username
- Sort key will be the post id build in a specific way:
    - If it's just a post, goes the post id as sort key.
    - If post it's a reply, the sort key will be built like this: `reply#<replied_post_id>#<post_id>`
    - If post it's a qupte, the sort key will be built like this: `<post_id>#quotes#<quoted_post_id>`
    This sort configuration tends as objective to:
        1. Show in the latest post quoted posts also but not replies(we should filter replies since they go for detailed ones).

### LikesT
- Primary key is post_id,
- Sort key is user username


## Tech details
- Check the domain class in case I missed something: ../diagrams/domainClassDiagram.puml and ../src/domain/
- Use localstack with DynamoDB and boto3
- Add some integration test with DynamoDB to see if it works.
