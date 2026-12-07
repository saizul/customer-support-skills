# Macro style guide

## Anatomy

| Field | Rule | Example |
| --- | --- | --- |
| id | intent + language suffix, lowercase, hyphens | `delivery-delay-en`, `delivery-delay-bn` |
| title | what the agent searches for | Delivery delayed - courier update |
| language | `en` or `bn` | bn |
| body | 40-150 words, greeting, answer, next step, sign-off | see below |
| tags | category plus product or channel | delivery, courier |

## Placeholders

Use double braces and snake_case: `{{customer_name}}`, `{{order_id}}`, `{{tracking_url}}`,
`{{eta}}`, `{{amount}}`, `{{agent_name}}`. The default allowed set is in the script; add
company-specific ones with `--allow`. Never use `{name}`, `[NAME]` or `XXX` - they get sent
unfilled. Every variable fact must be a placeholder; a macro must never contain a real
order number or phone number.

## Writing rules

- Agents personalise the first line; keep it generic but warm.
- Quote policy facts exactly ("within 7 days of delivery") and link the policy page.
- Offer one next step with a time frame.
- Bangla: আপনি form, Bangla script, natural word order. Keep brand and product names in English.
- No promises of refunds or compensation in a macro unless the policy always grants them.

## Example pair

```csv
id,title,language,body,tags
delivery-delay-en,Delivery delayed - courier update,en,"Hi {{customer_name}}, thanks for your patience. Order {{order_id}} is with the courier and should arrive by {{eta}}. You can track it here: {{tracking_url}}. If it has not arrived by then, reply here and I will chase it personally. Best regards, {{agent_name}}","delivery,courier"
delivery-delay-bn,ডেলিভারি দেরি - কুরিয়ার আপডেট,bn,"আসসালামু আলাইকুম {{customer_name}}, ধৈর্য ধরার জন্য ধন্যবাদ। অর্ডার {{order_id}} কুরিয়ারের কাছে আছে, {{eta}} এর মধ্যে পৌঁছানোর কথা। ট্র্যাক করতে পারবেন এখানে: {{tracking_url}}। এর মধ্যে না পেলে এখানে জানাবেন, আমি নিজে খোঁজ নেব। ধন্যবাদান্তে, {{agent_name}}","delivery,courier"
```

## Starter set (common in e-commerce and SaaS)

delivery-delay, where-is-my-order, change-address, cancel-order, refund-status,
return-how-to, exchange-size, payment-deducted-no-order, cod-availability, login-otp,
reset-password, account-delete, invoice-request, price-match-no, out-of-stock-restock,
damaged-item, wrong-item, warranty-claim, complaint-acknowledge, thanks-for-feedback.
