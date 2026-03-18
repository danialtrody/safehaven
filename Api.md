# API

## User APIs

---

### POST: `/auth/register` (public)

```json
// request
{
  "full_name": "string",
  "password": "string",
  "phone_number": "string",
  "role": "CITIZEN" | "MANAGER"
}

// response
{
  "id": "string",
  "full_name": "string",
  "phone_number": "string",
  "role": "CITIZEN" | "MANAGER",
  "no_show_count": 0
}
```

### POST: `/auth/login` (public)

```json
// request
{
  "phone_number": "string",
  "password": "string"
}

// response
{
  "token": "jwt-string",
    "id": "string",
    "full_name": "string",
    "phone_number": "string",
    "role": "CITIZEN" | "MANAGER",
    "is_blocked": "boolean",
    "no_show_count": "number"
}
```

<!--  refresh token -->

### PATCH: `/users/self` (auth required)

```json
// request (all optional)
{
  "full_name": "string",
  "phone_number": "string",
  "password": "string"
}

// response
{
  "id":"string",
    "full_name": "string",
  "phone_number": "string",
}
```

### PATCH: `/users/:userId/block` (auth required: MANAGER)

```json
// request
{
  "is_blocked": "boolean"
}

// response
{
  "user_id": "string",
  "is_blocked": "boolean",
    "full_name": "string",
    "phone_number": "string",
    "role": "CITIZEN" | "MANAGER",
    "no_show_count": "number"
}
```

---

## Shelter APIs

---

## Public (no auth)

### GET: `/shelters`

Query params (optional):

- `city`: `string`
- `status`: `string` _(OPEN_AVAILABLE / OPEN_FULL / CLOSED)_
- `wheelchair` : `string`

```json
// response
{
  "shelters": [
    {
      "id": "string",
      "name": "string",
      "address": {
        "street": "string",
        "city": "string",
        "zip_code": "string"
      },
      "latitude": "number",
      "longitude": "number",
      "max_capacity": "number",
      "status": "string",
      "is_wheelchair_accessible": "boolean",
      "pet_friendly": "boolean",
      "contact_phone": "string",
      "opening_hours": "string"
    }
  ]
}
```

### GET: `/shelters/:shelterId`

```json
// response
{
  "id": "string",
  "name": "string",
  "shelter_id": "string",
  "address": {
    "street": "string",
    "city": "string",
    "zip_code": "string"
  },
  "latitude": "number",
  "longitude": "number",
  "max_capacity": "number",
  "status": "string",
  "is_wheelchair_accessible": "boolean",
  "pet_friendly": "boolean",
  "contact_phone": "string",
  "opening_hours": "string"
}
```

---

## Private (auth required: CITIZEN or MANAGER)

---

## Manager (auth required: MANAGER)

### POST: `/shelters`

```json
// headers
// Authorization: Bearer <token>
//
// request
{
  "name": "string",
  "address": {
    "street": "string",
    "city": "string",
    "zip_code": "string"
  },
  "latitude": "number",
  "longitude": "number",
  "max_capacity": "number",
  "status": "string",
  "is_wheelchair_accessible": "boolean",
  "contact_phone": "string",
  "pet_friendly": "boolean",
  "opening_hours":"string",
}

// response
{
  "id":"""string",
  "name": "string",
  "address": {
    "street": "string",
    "city": "string",
    "zip_code": "string"
  },
  "latitude": "number",
  "longitude": "number",
  "max_capacity": "number",
  "status": "string",
  "is_wheelchair_accessible": "boolean",
  "contact_phone": "string",
  "pet_friendly": "boolean",
  "opening_hours":"string",
}
```

### PATCH: `/shelters/:shelterId`

```json
// headers
// Authorization: Bearer <token>
//
// request (all optional)
{
  "name": "string",
  "address": {
    "street": "string",
    "city": "string",
    "zip_code": "string"
  },
  "latitude": "number",
  "longitude": "number",
  "max_capacity": "number",
  "status": "string",
  "is_wheelchair_accessible": "boolean",
  "contact_phone": "string",
  "pet_friendly": "boolean",
  "opening_hours":"string",
}

// response
{
  "id":"""string",
  "name": "string",
  "address": {
    "street": "string",
    "city": "string",
    "zip_code": "string"
  },
  "latitude": "number",
  "longitude": "number",
  "max_capacity": "number",
  "status": "string",
  "is_wheelchair_accessible": "boolean",
  "contact_phone": "string",
  "pet_friendly": "boolean",
  "opening_hours":"string",
}
```

---

## Need APIs

---

## Private (auth required: CITIZEN or MANAGER)

### GET: `shelters/:shelterId/needs`

Query params (optional):

- `priority`: `string`
- `category`: `ENUM`

```json
// headers
// Authorization: Bearer <token>
//
// response
{
  "needs": [
    {
      "id": "string",
      "title": "string",
      "description": "string",
      "category": "ENUM",
      "quantity_needed": "number",
      "quantity_pledged": "number",
      "current_quantity": "number",
      "priority": "string"
    }
  ]
}
```

### GET: `shelters/:shelterId/needs/:needId`

```json
// headers
// Authorization: Bearer <token>
//
// response
{
  "id": "string",
  "title": "string",
  "description": "string",
  "category": "ENUM",
  "quantity_needed": "number",
  "quantity_pledged": "number",
  "current_quantity": "number",
  "priority": "string"
}
```

---

## Manager (auth required: MANAGER)

### POST: `shelters/:shelterId/needs`

```json
// headers
// Authorization: Bearer <token>
//
// request
{
  "title": "string",
  "description": "string",
  "category": "ENUM",
  "quantity_needed": "number",
  "current_quantity": "number",
  "priority": "string"
}
// response
{
  "id": "string",
  "title": "string",
  "description": "string",
  "category": "ENUM",
  "quantity_needed": "number",
  "priority": "string"
}
```

### PATCH: `shelters/:shelterId/needs/:needId`

```json
// headers
// Authorization: Bearer <token>
//
// request (all optional)
{
  "title": "string", ??
  "description": "string",
  "category": "ENUM",
  "quantity_needed": "number",
  "current_quantity": "number",
  "priority": "string"
}
// response
{
  "title": "string",
  "description": "string",
  "category": "ENUM",
  "quantity_needed": "number",
  "quantity_pledged": "number",
  "current_quantity": "number",
  "priority": "string"
}
```

### DELETE: `shelters/:shelterId/needs/:needId`

```json
// headers
// Authorization: Bearer <token>
//

// response
http.status

```

---

## Pledge APIs

---

## Citizen (auth required: CITIZEN)

### POST: `shelters/:shelterId/needs/:needId/pledges`

```json
// headers
// Authorization: Bearer <token>
//
// request
{
  "quantity": "number",
  "deadline": "Date"
}
// response
{
  "id": "string",
  "quantity": "number",
  "status": "ACTIVE",
  "deadline": "Date"
}
```

### GET: `shelters/:shelterId/pledges/self`

Query params (optional):

- `status`: `string` _(ACTIVE / CANCELLED / COMPLETED / NO_SHOW)_

```json
// headers
// Authorization: Bearer <token>
//
// response
{
  "pledges": [
    {
      "id": "string",
      "user_id": "string",
      "need_id": "string",
      "quantity": "number",
      "status": "string",
      "deadline": "Date"
    }
  ]
}
```

### PATCH: `shelters/:shelterId/needs/:needId/pledges/:pledgeId/status`

```json
// headers
// Authorization: Bearer <token>
//
// validaition ???


// request
{
  "status": "String"
}



// response
{
  "id": "string",
  "status": "String"
}
```

---

## Manager (auth required: MANAGER)

### GET: `manager/shelters/:shelterId/pledges`

Query params (optional):

- `status`: `string`

```json
// headers
// Authorization: Bearer <token>
//
// response
{
  "pledges": [
    {
      "id": "string",
      "user_id": "string",
      "need_id": "string",
      "quantity": "number",
      "status": "string"
    }
  ]
}
```
