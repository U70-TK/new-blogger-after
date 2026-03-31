# MicroBlogging App - User Stories

## Epic: User Accounts

- As a visitor, I can create a user profile with username and password so I can post.
- As a user, I can log in and obtain an authenticated token.
- As a user, I can view my profile and my posts.

## Epic: Posting

- As a user, I can create short text updates limited to 280 characters.
- As a user, I can view a global chronological feed of all posts.
- As a user, I can view another user's profile and their posts.

## Epic: Interactions

- As a user, I can like a post; likes are counted and unique per user-post.
- As a user, I can reply to a post (one level deep).

## Constraints / Non-Features

- No private messaging.
- No retweets or reposts.
- No follower graph — feed is global and chronological.

## Acceptance Criteria

- Backend provides REST API for auth, posts, likes, replies, and profiles.
- Frontend supports register/login, create posts, view feed, like, reply, and view profiles.
- All four services are containerized and orchestrated via docker-compose.
