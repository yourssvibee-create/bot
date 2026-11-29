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

# Step 1: Overview
STEP1 = {
    "title_input": 'input[name="title"]',
    "category_dropdown": '[data-testid="category-selector"]',
    "subcategory_dropdown": '[data-testid="subcategory-selector"]',
    "service_type_dropdown": '[data-testid="service-type-selector"]',
    "tag_input": 'input[placeholder*="tag" i]',
    "save_continue_btn": 'button:has-text("Save & Continue")',
}

# Step 2: Pricing (3 tiers)
STEP2: dict[str, str] = {}
for _i, _k in enumerate(("basic", "standard", "premium")):
    STEP2[f"tier_{_k}_name"] = f'input[name="packages[{_i}][title]"]'
    STEP2[f"tier_{_k}_desc"] = f'textarea[name="packages[{_i}][description]"]'
    STEP2[f"tier_{_k}_delivery_days"] = f'select[name="packages[{_i}][delivery_time]"]'
    STEP2[f"tier_{_k}_revisions"] = f'select[name="packages[{_i}][revisions]"]'
    STEP2[f"tier_{_k}_price"] = f'input[name="packages[{_i}][price]"]'
STEP2["save_continue_btn"] = 'button:has-text("Save & Continue")'

# Step 3: Description + FAQ
STEP3 = {
    "description_textarea": 'textarea[name="description"]',
    "faq_add_btn": 'button:has-text("Add FAQ")',
    "faq_question_input": 'input[name*="faq"][name*="question"]',
    "faq_answer_textarea": 'textarea[name*="faq"][name*="answer"]',
    "save_continue_btn": 'button:has-text("Save & Continue")',
}

# Step 4: Requirements
STEP4 = {
    "requirement_add_btn": 'button:has-text("Add Requirement")',
    "requirement_text": 'textarea[name*="requirement"]',
    "requirement_required_checkbox": 'input[name*="mandatory"]',
    "save_continue_btn": 'button:has-text("Save & Continue")',
}

# Step 5: Gallery
STEP5 = {
    "image_upload_input": 'input[type="file"][accept*="image"]',
    "video_upload_input": 'input[type="file"][accept*="video"]',
    "upload_complete_marker": '[data-testid="upload-complete"]',
    "video_upload_complete_marker": '[data-testid="video-upload-complete"]',
    "save_continue_btn": 'button:has-text("Save & Continue")',
}

# Step 6: Publish
STEP6 = {
    "publish_btn": 'button:has-text("Publish Gig")',
    "save_draft_btn": 'button:has-text("Save as Draft")',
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
