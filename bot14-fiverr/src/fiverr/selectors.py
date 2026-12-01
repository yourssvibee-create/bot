"""All Fiverr dashboard selectors in one place.

When Fiverr updates their UI, only this file changes. Selectors are
best-guess CSS/XPath; replace with real values after inspecting the
seller dashboard (Chrome DevTools) on the user's account.
"""
from __future__ import annotations

# URL templates
LOGIN_URL = "https://www.fiverr.com/login"
SELLER_DASHBOARD_URL = "https://www.fiverr.com/users/{username}/seller_dashboard"
CREATE_GIG_URL = "https://www.fiverr.com/users/{username}/gigs/new"
MANAGE_GIGS_URL = "https://www.fiverr.com/users/{username}/manage_gigs"

# Step 1: Overview — extracted from live DOM 2026-11-30 via dump_fiverr_dom.py
# Fiverr uses React-Select ("orca-combo-box-container") with dynamic IDs, so
# dropdowns are located by their preceding <label> text, not by ID.
STEP1 = {
    "title_input": 'textarea[maxlength="80"][placeholder*="really good at"]',
    "category_dropdown": 'label:has-text("Category") + .orca-combo-box-container, '
                         'label:has-text("Category") ~ .orca-combo-box-container',
    "subcategory_dropdown": '.orca-combo-box-container:has-text("SELECT A SUBCATEGORY")',
    # Fiverr-regular doesn't surface a service-type dropdown on Step 1; kept
    # as a best-effort for future Pro flow.
    "service_type_dropdown": '.orca-combo-box-container:has-text("SELECT A SERVICE TYPE")',
    "tag_input": 'input[role="combobox"][aria-owns="ReactTags-listbox"]',
    "save_continue_btn": 'button[role="button"]:has-text("Save & Continue")',
}

# Step 2: Pricing — extracted 2026-12-01 via watch_wizard.py (dump #09).
# Fiverr uses index-based DOM: the 3 package columns share the same selectors
# repeated — locate by `nth(0|1|2)` in Playwright, not by [name="packages[N]"].
# Delivery days / revisions render as custom dropdowns (not <select>) that
# only appear after pricing tier is chosen; located by nearby label text.
STEP2 = {
    # Repeated across all 3 tiers — iterate with nth(0|1|2)
    "tier_name_textareas": 'textarea[placeholder="Name your package"][maxlength="35"]',
    "tier_desc_textareas": 'textarea[placeholder*="Describe the details"][maxlength="100"]',
    "tier_price_inputs": 'input.price-input[type="number"]',
    # Extras block (below tiers)
    "extra_price_stepper": 'input.price-stepper[type="number"]',
    # Delivery days / revisions dropdowns — Fiverr renders them as combo-boxes
    # above each tier column; stable selector is the column div + label.
    "tier_delivery_dropdown": 'div:has(> label:has-text("Delivery")) [role="combobox"]',
    "tier_revisions_dropdown": 'div:has(> label:has-text("Revisions")) [role="combobox"]',
    "save_continue_btn": 'button[role="button"]:has-text("Save & Continue")',
    "back_btn": 'button[role="button"]:has-text("Back")',
}

# Step 3: Description + FAQ — dump #10 showed the description is a
# contenteditable rich-text editor (NOT <textarea>). Toolbar buttons expose
# value="ordered"/"bullet" for lists. FAQ "Add FAQ" button is stable text.
STEP3 = {
    # Rich-text editor — Fiverr uses Draft.js / contenteditable.
    "description_editor": '[contenteditable="true"][role="textbox"], '
                          '.public-DraftEditor-content, '
                          'div[contenteditable="true"]',
    "description_wrapper": 'div:has(> label:has-text("Description")) [contenteditable="true"]',
    "faq_add_btn": 'button[type="button"]:has-text("Add FAQ")',
    # FAQ Q/A inputs appear after clicking + Add FAQ; identify by order within
    # the newly-rendered FAQ row.
    "faq_question_input": 'input[placeholder*="question" i], input[placeholder*="Add a Question" i]',
    "faq_answer_textarea": 'textarea[placeholder*="answer" i], textarea[placeholder*="Add an Answer" i]',
    "save_continue_btn": 'button[role="button"]:has-text("Save & Continue")',
}

# Step 4: Requirements — not captured in the watch run (user may have skipped).
# Based on Fiverr convention + the manage_gigs URL pattern (?wizard=3&tab=requirements):
STEP4 = {
    "requirement_add_btn": 'button:has-text("Add New Question"), button:has-text("Add Requirement")',
    "requirement_text": 'textarea[placeholder*="question" i][maxlength], textarea[placeholder*="requirement" i]',
    "requirement_required_checkbox": 'input[type="checkbox"][name*="mandatory"], '
                                     'input[type="checkbox"][name*="required"]',
    "save_continue_btn": 'button[role="button"]:has-text("Save & Continue")',
}

# Step 5: Gallery — dump #15 confirmed 3 stable-ID file inputs.
STEP5 = {
    "image_upload_input": 'input[type="file"]#image',
    "video_upload_input": 'input[type="file"]#video',
    "pdf_upload_input": 'input[type="file"]#pdf',
    # No data-testid for upload-complete; detect by image preview thumbnail appearing.
    "upload_complete_marker": 'img[src*="fiverr"][src*="/gigs/"]',
    "video_upload_complete_marker": 'video, [class*="video-preview"]',
    "save_continue_btn": 'button[role="button"]:has-text("Save & Continue")',
}

# Step 6: Publish — dump #16 confirmed exact button text "Publish Gig".
STEP6 = {
    "publish_btn": 'button:has-text("Publish Gig")',
    "save_draft_btn": 'button[role="button"]:has-text("Save")',
    "preview_btn": 'button[role="button"]:has-text("Save & Preview")',
}

# Order delivery flow
DELIVERY = {
    "order_url": "https://www.fiverr.com/users/{username}/orders/{order_id}",
    "deliver_now_btn": 'button:has-text("Deliver Now")',
    "delivery_message_textarea": 'textarea[name="delivery_message"]',
    "attachment_input": 'input[type="file"][name*="attachment"]',
    "submit_delivery_btn": 'button:has-text("Submit Delivery")',
    "delivered_confirmation": '[data-testid="order-delivered"]',
}

# Success / error indicators
SUCCESS = {
    "gig_live_indicator": '[data-testid="gig-status-active"]',
    "gig_url_pattern": r"/gigs/(?P<gig_id>\d+)",
}

ERRORS = {
    "captcha_present": 'iframe[src*="recaptcha"], iframe[src*="hcaptcha"]',
    "rate_limit_banner": '[role="alert"]:has-text("too many")',
    "auth_expired_link": 'a[href="/login"]',
}
