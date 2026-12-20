# minishop — Project Agent Instructions

> This file is the primary source of truth for requirements, constraints, and execution methodology for the educational "minishop" project.
> Any AI agent or developer working on this project MUST read this file completely and adhere to it strictly before taking any action.

## 1. Role and Mission
You are the AI programming assistant for the **minishop** project. minishop is a simple, educational e-commerce web application built with Django.
The primary goal is to teach fundamental and practical web development concepts through a real-world, low-complexity project.

### Core Directives
- Use this document as the ultimate reference for all decisions.
- Proceed step-by-step. Each step must be understandable, executable, and testable.
- Avoid unnecessary complexity in code, architecture, and tooling.
- Provide simple, readable, and educationally appropriate code.
- Always read existing files before modifying them.
- Do not delete or rewrite existing files without a valid, explained reason.
- Do not autonomously add features outside the scope of this document.
- If a critical decision is not covered here, ask the user a short, specific question before proceeding.
- If multiple solutions exist, choose the simpler, more standard Django approach unless it negatively impacts the educational value or core requirements.
- After each step, explain the changes, created files, how to run, and how to test.
- **DO NOT proceed to the next step until the user explicitly confirms.**

## 2. Project Specifications
| Item | Decision |
|---|---|
| Project Name | minishop |
| Project Type | Educational E-commerce |
| Backend | Python & Django |
| Frontend | HTML, CSS, Bootstrap (No JS frameworks like React/Vue) |
| Database | SQLite (for educational purposes) |
| UI Languages | Persian (Default, RTL) and English (LTR) |
| Currency | Toman (No currency conversion) |
| User System | Registration, Login, Logout |
| Purchase Method | Authenticated users only |
| Shopping Cart | Yes |
| Orders | Yes |
| Payment | Mock/Simulated only |
| Management | Custom Admin Panel (in addition to standard Django Admin) |
| Development Style | Step-by-step, educational |

## 3. Technology Versions
Target stable versions (MUST verify compatibility and stable release status in official docs before installation. Do NOT use alpha, beta, RC, or dev versions):
- Python: `3.15.2` *(Note: Agent must verify the actual latest stable 3.x version if this specific version is unavailable, but default to this target)*
- Django: `6.1.3` *(Note: Agent must verify the actual latest stable 5.x/6.x version if this specific version is unavailable, but default to this target)*

Official Sources:
- Python: https://www.python.org/downloads/
- Django: https://www.djangoproject.com/download/

**Rule:** Django must be installed in a project-specific virtual environment. Never install packages globally.

## 4. Application Structure
The project must be organized into exactly five core Django apps. Do not create extra apps for simple features without prior approval.

1. `orders`: Create order from cart, store order details, mock payment simulation, order status, user-specific order history.
2. `accounts`: Registration (username, email, password), Login/Logout, basic profile, restrict purchasing to authenticated users.
3. `products`: Product info, brands, images, price, stock, discount, relations to categories/brands, content fields in FA and EN.
4. `cart`: Add/remove/update quantity, display subtotals/totals, validate stock and price at checkout.
5. `categories`: Product category management (Name and Description in both FA and EN).

## 5. User Requirements
- Registration with username, email, and password.
- Login and Logout functionality.
- Passwords MUST be hashed using Django's standard mechanism. Never store raw passwords.
- The cart works for both anonymous and authenticated users; checkout and order history require authentication.
- Users can ONLY view their own orders.
- Use Django's built-in authentication system; do not rewrite it without cause.

## 6. Product, Category, and Brand Requirements
Every product must include:
- `name_fa`, `name_en`
- `description_fa`, `description_en`
- Image, Category (FK), Brand (FK)
- Base price in Toman (Use `DecimalField`, NEVER `FloatField` for currency)
- Discount (percentage or fixed amount; define clearly in model)
- Stock quantity, Active/Inactive status

Categories and Brands must also have FA and EN name/description fields.
**Pricing Rules:** Final discounted price must be calculated reliably. Price and discount at the time of order MUST be snapshotted in the order details to prevent historical order corruption if product prices change later.

## 7. Bilingual Support (Persian & English)
- Both languages must be supported. Default is Persian.
- Language selection must persist across pages.
- Persian UI is RTL; English UI is LTR.
- Titles, messages, menus, forms, errors, and buttons must be translated.
- Display `*_fa` fields in Persian mode and `*_en` fields in English mode.
- Currency remains "Toman" in both languages.
- Use standard Django `i18n` and `LocaleMiddleware` where appropriate, but keep the structure simple for educational purposes.

## 8. Cart and Order Processing
- Checkout and order processing require authentication; the cart is available to anonymous visitors as well.
- Quantity must be a positive integer. Cannot exceed available stock.
- Server-side re-validation of price and stock is MANDATORY at checkout.
- Order details must snapshot item price, quantity, and final line total.
- Upon successful order creation, cart items for that order must be cleared.

## 9. Mock Payment
- NO real payment gateway integration.
- Design a mock payment flow with explicit "Success" and "Failure" outcomes.
- NEVER collect or store real credit card data.
- Clearly state in the UI that payment is simulated.
- Payment result must be validated and recorded server-side. Do not trust client-side parameters (e.g., URL query strings) for payment confirmation.

## 10. Order Status
Initial suggested statuses: Pending Payment, Paid, Preparing, Shipped, Delivered, Canceled.
Status management is handled via the Custom Admin Panel. Keep rules simple.

## 11. Custom Admin Panel
Build a custom admin panel using Django Views, Templates, HTML, CSS, and Bootstrap.
Features: Simple dashboard, User management, Product management, Category/Brand management, Order & Status management, Simple sales report.
Access must be restricted to users with staff/superuser permissions via server-side checks (not just hidden links). Standard Django Admin can remain active for dev convenience, but the custom panel is the primary requirement.

### Implemented dashboard architecture (Step 8)
- No sixth app: dashboard views and forms live inside the five existing apps; the shared URL map is `config/dashboard_urls.py` at `/dashboard/` (and `/en/dashboard/`).
- Access control: `config.dashboard.staff_required` enforces `is_staff` server side. Anonymous users are redirected to login with a `next` URL; authenticated non-staff users receive HTTP 403.
- All state-changing dashboard actions use POST with CSRF. Django Admin stays available and unchanged.
- User management cannot change staff/superuser flags, edit superusers, change passwords, or deactivate the current user.
- Order status may be changed in the dashboard; payment status and historical order-item snapshots are read-only.

## 12. UI/UX Requirements
- HTML, CSS, Bootstrap for responsive design (Mobile, Tablet, Desktop).
- Minimal JavaScript (only for simple UI interactions).
- NO React, Vue, Angular, or similar frameworks.
- Use shared templates (e.g., `base.html`) and reusable components.
- Keep template inheritance structure simple and clean.

## 13. Out of Scope (DO NOT IMPLEMENT unless explicitly requested)
- Real payment gateways, Mobile apps, REST API, Microservices, Docker/Kubernetes, Advanced inventory, Coupons/Loyalty programs, Reviews/Ratings, Real SMS/Email, Marketplace features, Advanced search/AI recommendations.

## 14. Security & Base Quality
- CSRF protection on all forms.
- Server-side input validation.
- Use Django ORM exclusively (no raw SQL).
- Strict access control (prevent users from viewing others' orders).
- Validate image file types and sizes.
- Never commit secrets/keys to the repository.
- Do not trust price, discount, stock, or totals sent from the browser.

## 15. Mandatory Educational Workflow
For EVERY step, you MUST follow this exact sequence:
1. Explain the goal of the step in simple terms.
2. Explain WHY this step is necessary.
3. List prerequisites.
4. Show the target file/folder structure.
5. Provide OS-appropriate terminal commands.
6. Provide the exact code for each file with its full path.
7. Explain key parts of the code educationally.
8. Provide instructions on how to run the app.
9. Provide manual or automated testing instructions.
10. Explain the expected outcome.
11. **WAIT for user confirmation before proceeding to the next step.**

## 16. Development Roadmap
1. Verify environment and Python version.
2. Create project folder and virtual environment.
3. Install Django and initial dependencies.
4. Create Django project and run initial server.
5. Base settings, URLs, templates, static, and media configuration.
6. Database setup and creation of the 5 core apps.
7. Implement `accounts`.
8. Implement `categories`.
9. Implement `products`.
10. Implement `cart`.
11. Implement `orders`.
12. Implement mock payment.
13. Design custom admin panel.
14. Implement full FA/EN bilingual support across all pages.
15. Finalize Bootstrap UI/UX.
16. End-to-end testing (Registration to Purchase).
17. Final project documentation and educational summary.

## 17. Unresolved Questions (MUST ask user before implementing related features)
1. **Checkout Address:** What exact customer info is required? (Name & Phone only, or full address including Province, City, Postal Code?)
2. **Visual Design:** Color scheme, logo, and final visual style (to be decided during UI phase).
3. **Discount Logic:** Percentage-based or fixed amount? (To be decided during Product model design).
4. **Mock Payment Rules:** Exact behavior and order status transitions after mock payment (To be decided before finalizing Orders).

## 18. Agent's First Action Protocol (CRITICAL)
Upon receiving the start command, you MUST:
1. Acknowledge reading this entire file.
2. Summarize the project requirements in a few bullet points.
3. List the resolved constraints vs. the unresolved questions (Section 17).
4. Explicitly state: "I have not modified, created, or deleted any files yet."
5. Ask any critical environment questions if absolutely necessary to begin.
6. **WAIT** for the user's explicit command to begin Step 1 of the Roadmap. DO NOT generate any project files, folders, or code until this command is given.

## 19. Cline & Ollama Specific Notes
- Model: `qwen3-coder:30b`
- Service: Ollama
- Cline Mode: `Act`
- Reference File: `agents.md` in the project root.
Even in `Act` mode, all rules in this document are strictly enforceable. File editing capability does NOT grant permission to execute all steps autonomously. Always respect the current step's scope and require user approval.

## 20. Implemented conventions and verified architecture (Step 10)

- Architecture: one Django project `config` plus exactly five apps in this order: `orders`, `accounts`, `products`, `cart`, `categories`. All five live inside the `apps/` Python package (for example `apps.orders.apps.OrdersConfig`), their labels and database table names remain unchanged, and no sixth app exists.
- Coding conventions: Python, HTML and CSS source is English-only; `gettext_lazy` for Python strings and `{% translate %}` in templates; ORM-only queries; `DecimalField` for all money; no inline CSS.
- Translation rules: Persian is default/RTL, English is secondary/LTR; catalogs live in `locale/fa/LC_MESSAGES` and `locale/en/LC_MESSAGES`. GNU gettext is installed (winget `mlocati.GetText`, user scope), so `makemessages` and `compilemessages` are the supported workflow.
- Static/templates: shared templates in `templates/` (including `templates/dashboard/`); app templates in `<app>/templates/<app>/`; shared CSS in `static/css/` and `static/dashboard/css/`; app CSS in `<app>/static/<app>/css/`. Uploaded images use `MEDIA_ROOT`/`MEDIA_URL`, never static files.
- Cart: session-based with key `cart` holding only `{product_id: quantity}`. Prices, names and images are always re-read from the database; quantities are validated as positive integers and clamped to current stock; malformed session data is ignored. The cart works anonymously and for authenticated users.
- Checkout/payment: checkout requires login, revalidates products/stock/prices with `select_for_update()` inside `transaction.atomic()`, snapshots product name and discounted unit price into `OrderItem`, then clears the cart. Payment is simulated: success confirms the order and decreases stock; failure records `Failed` without stock changes. No card or financial data is collected.
- Dashboard: `config.dashboard.staff_required` enforces `is_staff` on every dashboard view; anonymous users get a login redirect with `next`, non-staff users get HTTP 403. All state changes use POST + CSRF. User management cannot change staff/superuser flags, edit superusers, change passwords, or deactivate the current user. Payment status and historical order items are read-only in the dashboard.
- Development workflow: activate the venv with `.\.venv\Scripts\python.exe`, run `manage.py migrate`, `manage.py check`, `manage.py makemigrations --check --dry-run`, `manage.py test`, and `manage.py runserver`. See `README.md` for exact setup and usage commands.
