# Credit Approval System - API Documentation

## Base URL
```
http://localhost:8000/api/
```

## Authentication
Currently, the API does not require authentication. In production, add token-based authentication.

---

## API Endpoints

### 1. Register Customer

**Endpoint:** `POST /register`

Creates a new customer with an automatically calculated approved limit based on monthly salary.

**Approved Limit Calculation:**
```
approved_limit = 36 * monthly_salary (rounded to nearest lakh)
```

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "age": 30,
  "monthly_income": 50000,
  "phone_number": "9876543210"
}
```

**Response (201 Created):**
```json
{
  "customer_id": 1,
  "name": "John Doe",
  "age": 30,
  "monthly_income": 50000,
  "approved_limit": 1800000,
  "phone_number": "9876543210"
}
```

**Error Responses:**
- `400 Bad Request`: Missing or invalid fields
- `500 Internal Server Error`: Server-side error

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "age": 30,
    "monthly_income": 50000,
    "phone_number": "9876543210"
  }'
```

---

### 2. Check Loan Eligibility

**Endpoint:** `POST /check-eligibility`

Evaluates loan eligibility based on customer credit score and loan parameters without creating the loan.

**Credit Score Components (0-100):**
1. Past loans paid on time (0-20 points)
2. Number of loans taken (0-15 points)
3. Loan activity in current year (0-10 points)
4. Loan approved volume (0-5 points)
5. If sum of current loans > approved limit → score = 0

**Approval Rules:**
- Score > 50: Approve any loan
- Score 30-50: Approve only if interest_rate > 12%
- Score 10-30: Approve only if interest_rate > 16%
- Score < 10: Reject all loans
- If sum of all EMIs > 50% of monthly salary: Reject

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "customer_id": 1,
  "loan_amount": 100000,
  "interest_rate": 12,
  "tenure": 12
}
```

**Response (200 OK):**
```json
{
  "customer_id": 1,
  "approval": true,
  "interest_rate": 12,
  "corrected_interest_rate": 12,
  "tenure": 12,
  "monthly_installment": 8884.90
}
```

**Response if needs correction (200 OK):**
```json
{
  "customer_id": 1,
  "approval": true,
  "interest_rate": 10,
  "corrected_interest_rate": 16,
  "tenure": 24,
  "monthly_installment": 4856.33
}
```

**Response if rejected (200 OK):**
```json
{
  "customer_id": 1,
  "approval": false,
  "interest_rate": 12,
  "corrected_interest_rate": 12,
  "tenure": 12,
  "monthly_installment": 8884.90
}
```

**Error Responses:**
- `400 Bad Request`: Missing or invalid fields
- `404 Not Found`: Customer not found
- `500 Internal Server Error`: Server-side error

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/check-eligibility \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 12,
    "tenure": 12
  }'
```

---

### 3. Create Loan

**Endpoint:** `POST /create-loan`

Creates a new loan for a customer if they are eligible. Uses the same eligibility criteria as `/check-eligibility`.

**Request Headers:**
```
Content-Type: application/json
```

**Request Body:**
```json
{
  "customer_id": 1,
  "loan_amount": 100000,
  "interest_rate": 12,
  "tenure": 12
}
```

**Response if approved (201 Created):**
```json
{
  "loan_id": 1001,
  "customer_id": 1,
  "loan_approved": true,
  "message": "Loan approved and created successfully",
  "monthly_installment": 8884.90
}
```

**Response if rejected (400 Bad Request):**
```json
{
  "loan_id": null,
  "customer_id": 1,
  "loan_approved": false,
  "message": "Sum of all EMIs exceeds 50% of monthly salary",
  "monthly_installment": 8884.90
}
```

**Error Responses:**
- `400 Bad Request`: Invalid request or eligibility criteria not met
- `404 Not Found`: Customer not found
- `500 Internal Server Error`: Server-side error

**cURL Example:**
```bash
curl -X POST http://localhost:8000/api/create-loan \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 12,
    "tenure": 12
  }'
```

---

### 4. View Loan Details

**Endpoint:** `GET /view-loan/{loan_id}`

Retrieves complete details of a specific loan including customer information.

**URL Parameters:**
- `loan_id` (integer, required): The ID of the loan to view

**Response (200 OK):**
```json
{
  "loan_id": 1001,
  "customer": {
    "customer_id": 1,
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "9876543210",
    "age": 30
  },
  "loan_amount": 100000,
  "interest_rate": 12,
  "monthly_installment": 8884.90,
  "tenure": 12
}
```

**Error Responses:**
- `404 Not Found`: Loan not found
- `500 Internal Server Error`: Server-side error

**cURL Example:**
```bash
curl -X GET http://localhost:8000/api/view-loan/1001
```

---

### 5. View Customer Loans

**Endpoint:** `GET /view-loans/{customer_id}`

Retrieves all active loans for a specific customer.

**URL Parameters:**
- `customer_id` (integer, required): The ID of the customer

**Response (200 OK):**
```json
[
  {
    "loan_id": 1001,
    "loan_amount": 100000,
    "interest_rate": 12,
    "monthly_installment": 8884.90,
    "repayments_left": 10
  },
  {
    "loan_id": 1002,
    "loan_amount": 150000,
    "interest_rate": 13,
    "monthly_installment": 6532.45,
    "repayments_left": 18
  }
]
```

**Response if no loans (200 OK):**
```json
[]
```

**Error Responses:**
- `404 Not Found`: Customer not found
- `500 Internal Server Error`: Server-side error

**cURL Example:**
```bash
curl -X GET http://localhost:8000/api/view-loans/1
```

---

## EMI Calculation

The system uses the **Compound Interest Formula** for monthly EMI calculation:

**Formula:**
```
EMI = P × [r(1+r)^n] / [(1+r)^n - 1]
```

**Where:**
- P = Loan Amount (Principal)
- r = Monthly Interest Rate (Annual Rate ÷ 1200)
- n = Number of Months (Tenure)

**Example:**
```
Loan Amount: 100,000
Interest Rate: 12% per annum
Tenure: 12 months

Monthly Rate (r) = 12 / 1200 = 0.01
EMI = 100,000 × [0.01(1.01)^12] / [(1.01)^12 - 1]
    = 100,000 × [0.01126825 / 0.126825]
    = 8,884.90
```

---

## Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful GET request or eligibility check |
| 201 | Created | Successful POST request (customer/loan creation) |
| 400 | Bad Request | Invalid input data or eligibility not met |
| 404 | Not Found | Resource (customer/loan) not found |
| 500 | Internal Server Error | Server-side error |

---

## Error Handling

All error responses follow this format:

**Format 1 - Field Validation Errors:**
```json
{
  "errors": {
    "field_name": ["Error message"],
    "another_field": ["Error message 1", "Error message 2"]
  }
}
```

**Format 2 - General Errors:**
```json
{
  "error": "Error message description"
}
```

**Example:**
```json
{
  "errors": {
    "monthly_income": ["Ensure this field is greater than 0."],
    "phone_number": ["This field may not be blank."]
  }
}
```

---

## Interest Rate Correction

If the provided interest rate doesn't meet the credit score requirements, the system automatically corrects it:

**Example:**
- Credit Score: 20 (requires interest_rate > 16%)
- Requested Interest Rate: 10%
- Corrected Interest Rate: 16%

In the response, both `interest_rate` (original) and `corrected_interest_rate` are provided for transparency.

---

## Testing the API

### Using Postman

1. **Register Customer:**
   - Method: POST
   - URL: `http://localhost:8000/api/register`
   - Body (JSON):
   ```json
   {
     "first_name": "John",
     "last_name": "Doe",
     "age": 30,
     "monthly_income": 50000,
     "phone_number": "9876543210"
   }
   ```

2. **Check Eligibility:**
   - Method: POST
   - URL: `http://localhost:8000/api/check-eligibility`
   - Body (JSON):
   ```json
   {
     "customer_id": 1,
     "loan_amount": 100000,
     "interest_rate": 12,
     "tenure": 12
   }
   ```

3. **Create Loan:**
   - Method: POST
   - URL: `http://localhost:8000/api/create-loan`
   - Body (JSON):
   ```json
   {
     "customer_id": 1,
     "loan_amount": 100000,
     "interest_rate": 12,
     "tenure": 12
   }
   ```

4. **View Loan:**
   - Method: GET
   - URL: `http://localhost:8000/api/view-loan/1001`

5. **View Customer Loans:**
   - Method: GET
   - URL: `http://localhost:8000/api/view-loans/1`

---

## Rate Limiting (Future Enhancement)

Currently, there are no rate limits. For production, implement:
- Request throttling per IP address
- User-based throttling
- Burst protection

---

## Pagination (Future Enhancement)

List endpoints can be enhanced with pagination:
- Default page size: 100 items
- Querystring: `?page=2`

---

## Webhooks (Future Enhancement)

Consider implementing webhooks for:
- Loan approval notifications
- EMI payment reminders
- Loan completion alerts

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024-01-20 | Initial API release |

---

## Support

For issues, questions, or feature requests, please contact the development team or open an issue on GitHub.
