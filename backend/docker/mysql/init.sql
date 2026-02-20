CREATE TABLE IF NOT EXISTS `user` (
    username VARCHAR(50) PRIMARY KEY,
    name     VARCHAR(100) NOT NULL,
    surname  VARCHAR(100) NOT NULL,
    country  VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS account (
    email    VARCHAR(255) PRIMARY KEY,
    password VARCHAR(255) NOT NULL,
    username VARCHAR(50)  NOT NULL UNIQUE,
    CONSTRAINT fk_account_user FOREIGN KEY (username) REFERENCES `user`(username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS post (
    id         VARCHAR(26)  PRIMARY KEY,
    content    TEXT         NOT NULL,
    author     VARCHAR(50)  NOT NULL,
    replies_to VARCHAR(26)  NULL,
    quotes     VARCHAR(26)  NULL,
    CONSTRAINT fk_post_author     FOREIGN KEY (author)     REFERENCES `user`(username),
    CONSTRAINT fk_post_replies_to FOREIGN KEY (replies_to) REFERENCES post(id) ON DELETE SET NULL,
    CONSTRAINT fk_post_quotes     FOREIGN KEY (quotes)     REFERENCES post(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `like` (
    username VARCHAR(50) NOT NULL,
    post_id  VARCHAR(26) NOT NULL,
    PRIMARY KEY (username, post_id),
    CONSTRAINT fk_like_user FOREIGN KEY (username) REFERENCES `user`(username),
    CONSTRAINT fk_like_post FOREIGN KEY (post_id)  REFERENCES post(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
