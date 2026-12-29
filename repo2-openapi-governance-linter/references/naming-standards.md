# RESTful API Naming Standards

## 1. Resource URI Guidelines

### Plural Nouns for Resources
Always model collections and entities with nouns, never verbs. The HTTP method specifies the action.

- **Good**: `GET /api/v1/accounts`, `POST /api/v1/accounts`
- **Bad**: `GET /api/v1/getAccounts`, `POST /api/v1/createAccount`

### Multi-Word Path Segments
Use lowercase `kebab-case` for multi-word paths. Do not use camelCase or snake_case.

- **Good**: `/api/v1/order-items`, `/api/v1/shipping-addresses`
- **Bad**: `/api/v1/orderItems`, `/api/v1/shipping_addresses`

### Sub-Resources & Nesting
Limit URI nesting to a maximum of 2 levels below the root collection:

- **Good**: `/api/v1/organizations/{orgId}/projects/{projectId}`
- **Avoid**: `/api/v1/orgs/{orgId}/teams/{teamId}/projects/{projId}/tasks/{taskId}/comments` (Flatten to `/api/v1/tasks/{taskId}/comments`)

---

## 2. Query Parameters

Use `snake_case` or `camelCase` consistently across the enterprise. The default standard for this organization is `snake_case`:

- Filtering: `GET /api/v1/orders?order_status=pending&customer_id=123`
- Pagination: `GET /api/v1/orders?page_offset=0&page_limit=50`
- Sorting: `GET /api/v1/orders?sort_by=created_at&sort_direction=desc`

---

## 3. Standard HTTP Status Codes

| Code | Meaning | Typical Usage |
| :--- | :--- | :--- |
| **200 OK** | Success | Response to `GET`, `PUT`, `PATCH`. Body contains entity or collection. |
| **201 Created** | Created | Response to `POST`. Includes `Location` header to newly created resource. |
| **202 Accepted** | Accepted | Asynchronous or background job initiated. |
| **204 No Content** | Deleted / Done | Response to `DELETE` or empty `PUT`. No body payload. |
| **400 Bad Request** | Invalid Input | Malformed JSON, failed syntax or business validation. |
| **401 Unauthorized** | Unauthenticated | Missing, expired, or invalid Bearer token. |
| **403 Forbidden** | Denied | Authenticated caller lacks RBAC permissions for the target resource. |
| **404 Not Found** | Missing Resource | Target URI or entity ID does not exist in the tenant scope. |
| **409 Conflict** | State Conflict | Optimistic locking failure, concurrent modification, or duplicate unique key. |
| **422 Unprocessable** | Semantic Error | Valid syntax, but violates domain constraints. |
| **429 Too Many Requests** | Rate Limited | Exceeded quota. Includes `Retry-After` header. |
| **500 Internal Error** | System Failure | Unhandled server exception. Never expose raw stack traces. |
