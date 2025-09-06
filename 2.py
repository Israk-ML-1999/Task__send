import requests
import json

# === CONFIG ===
GROUP_ID = "5da1b89afc724d978fda32a73ff7baffa1c0d48c"  # from your URL
TXT_FILE = "recipients.txt"  # one email per line

# CSRF token (from headers in DevTools)
CSRF_TOKEN = "a2a7b7c09d7e914baa383e4a7076c37df429b22e2d008b9f863966560760f2cc"

# Copy your full cookie string from DevTools (Request headers → cookie)
COOKIE_STRING = """
laravel_session=eyJpdiI6Im1QV0RDcnB6d2Fhd0pSQXduaUs4dGc9PSIsInZhbHVlIjoiNnJmaWMzRERPWEdVT2ZIN2JNQkpqVGtBc0pJb0NUS1ZmOWxlOEU3Um44bkcyOVU3OGtvL3hlOFFEeFZQejErbUlqTVlCejluVGlXM0VKS1pkcU5nNGxkN3B1TTV6aEZlTThtSXJwWE1TSFZIa0hIRlRQemMvSXlIWnNoeWlMaTAiLCJtYWMiOiI2NGE3OGE1MzEzYTEzZjgwNzJlY2VlYzBiYzk0YWE1OGI1NTZhOGFhYmE4NGZkMDQwMjdiMDg1ZGY1M2JiYTU1IiwidGFnIjoiIn0%3D; exp_branches=q1bKzS7RNTS1NDbRLUpNzywuKUosyczP0y3ILygtULKKVsovykzPzEvMUdJRMlSKrQUA; __cf_bm=8GXHuU2.6uB41I5ExSJ0jKxGojNoyv0LfNu4gXqKt9o-1757069597-1.0.1.1-IA5uiU36gV1zU4FFNmm8gGMqENX5IcJsvx_ex3xR_D8BLvp4JiE.jPje0vljYuzlRj0n4FyVEWynoN5U9RhzTHMmt8bJoAGvvws44AR0P.4; exp_guest_id=bf7a7c146d.1757069596; sessionLandingPage=snseats.signnow.com/purchase/business_plans/pricing; _ga=GA1.1.2047857588.1757069598; sn_business_pricing_visit=1; _gcl_au=1.1.1129803993.1757069599; FPAU=1.2.2075653995.1757069600; _clck=hk05cx%5E2%5Efz2%5E0%5E2074; _fbp=fb.1.1757069600244.1195660996; usi_eligible=1; gtm_upd=dbc.f.nc.vbb@gmail.com; usi_id=1ylrc1_1757069624; user_id_cookie_md5_hashed_mail=62f920982081effe559abe6382ffee38; _uetsid=198265f701991000929840c0f09aba8c; _uetvid=198265f701991000a72479761be64b05; userHashes=%7B%22email%22%3A%22dbc.f.nc.vbb%40gmail.com%22%2C%22sha256%22%3A%226c38146e55090943a0e4c269feb8221e1559d827f51ebcf4e01b19b743c3fc8d%22%2C%22md5%22%3A%2262f920982081effe559abe6382ffee38%22%2C%22sha1%22%3A%22f036d8b75575cc0ac1dfd862e4cc7c4d52d18103%22%7D; _clsk=fqnced%5E1757069638763%5E3%5E1%5Eq.clarity.ms%2Fcollect; _gtmeec=eyJleHRlcm5hbF9pZCI6ImIxODU5NDlkZDM4ODkwNGI2ODk1YmIwODg4YTMxYTA2Mjk5OTE2NjA5YTM1YjI4OTM1YmIzOGRhZmE4MzY3MjIifQ%3D%3D; lang=en; crumb=ANu3Bo4D1whdWdUER69tv0KGwNCpjg4KN6UE-U6Imnq; SN_LOGSYSTEM_SESSION_ID=23d7774d8f4d4e4188b6a714083d5ef5; SN_TOKEN=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhcGlCZWFyZXJUb2tlbiI6IjEyODgyM2I1YmFhNDc3YTI4MTg4ZjM4NzU1NmEwYTI4ZGU1MTI2ZDlhZTRjNWQ1MGEyNGMwMTgzNWZlMjI1M2YzYWE0OGIyNGM4ZDc1M2ZiMTMwYjNiZDQ2YmEwM2Y3Nzg1Y2ExMmRhZGZkNzY4MWM4YmVjOTk3MDE0YjhmYTAwOjI0OTUyMzIwNDM5MjE0N2Y0ZDhjMTgxMTliNjJlMGQ1IiwidXNlck5hbWUiOiJiZjQzZTkwMGRjOTY5NjU0NmYxOGM1NGE0M2Y5Nzc1ODc1N2NiNzIxZTQ2Yjo2ZmQ1NThhMjRlOGU1MzU5Njc3NTQzOGIzNzRiNmFkZSIsInVzZXJJZCI6IjM3N2Q5ZTU1YTFmNjQ1M2NhMjQ2MWI4ZjQ5MzkzZmM2YThlNDFjMTMiLCJpc1BhaWQiOmZhbHNlLCJvcmlnaW5hbF9pYXQiOjE3NTcwNjk2NjI3MjMsImlzQWlyU2xhdGUiOnRydWUsImlzU1NPIjpmYWxzZSwiaWF0IjoxNzU3MDY5NjYyLCJleHAiOjE3NTcxNTYwNjJ9.iRSR0ACzvtBi0D4kYaLKmgPvW1mEadUDCCk7xdk7tB4; CSRF-Token=a2a7b7c09d7e914baa383e4a7076c37df429b22e2d008b9f863966560760f2cc; smartlook-exp=original; GTM_Is_Trial_User=true; GTM_User_Id=377d9e55a1f6453ca2461b8f49393fc6a8e41c13; GTM_Subscription_Name=enterprise_free_trial; GTM_Subscription_Active=true; GTM_User_Created=2025-09-05T10; GTM_Is_Expired_Subscription=false; GTM_Is_Verified_User=true; GTM_Registration_Source=; GTM_Is_Internal_User=false; chat-app-com-type=2; chat-app-user-support-id=377d9e55a1f6453ca2461b8f49393fc6a8e41c13; chat-app-user-support-email=dbc.f.nc.vbb@gmail.com; usi_visitor=loggedin; collaboration-space-sn-20476-fdm-exp=collaboration; __stripe_mid=2687950a-8990-49df-b43d-9b80c47c2d00532d47; __stripe_sid=7ac824be-3d90-4795-940a-82fec90cc176ece7c1; enable-csrf-v2-exp=csrf-only-logs; sith-aa-test-exp=original; invite-status-discoverability-sn17661-fdm-exp=original; define-folder-for-shared-sent-docs-sn-23213-fdm-exp=experiment; temporary-hide-gdrive-exp=original; sn-crm-deals-exp=original; sn-essential-reports-by-templates-exp=sn-essential-reports-by-templates; invoice-builder-exp=original; sep-full-scale-exp=sep-updated-dropdown; api-connect-gmail-exp=original; sith-invoice-builder-entry-points-exp=original; sn-essential-reports-by-templates-completed-data-exp=original; gdrive-app-migration-exp=original; sn-help-menu-exp=original; sn-tasks-reminders-exp=original; sn-comments-exp=original; welcome_in_product=1; GTM_User_OrgName=fg%20dfgdfg's%20workspace; sn-promote-template-banner-in-documents-exp=original; eco-money-dashboard-for-sent-docs-exp=original; sn-contacts-onboard-from-missing-places-sn-23512-exp=sn-contacts-onboard-from-missing-places-sn-23512; snf-module-exp=original; snfiller-rct-exp=original; sessionPageViewCount=3; upd-alert-in-constructor-exp=original; sith-move-payment-modal-in-sidebar-exp=payment-panel; new-crm-fields-added-editor-exp=new-crm-fields-added-editor; use-image-instead-of-canvas-exp=original; substitute-pdf-exp=substitute; snfiller-aa-test-exp=original; make-adjustable-min-text-exp=make-adjustable-min-text; remove-calendar-icon-exp=original; sith-signer-role-without-fields-exp=sith-signer-role-without-fields; new-text-fields-exp=original; sn-s2s-auto-convert-viewer-to-signer-exp=original; send-invite-to-signing-group-exp=original; all-import-fields-options-in-one-exp=original; validation-text-added-exp=original; sith-lock-to-sign-prefill-exp=original; remove-ccn-exp=remove-ccn; fields-multi-select-exp=multi; send-to-sign-headers-redesign-exp=send-to-sign-headers-redesign; sith-all-settings-are-saved-exp=original; chat-app-success=1; editor-onboarding-exp=new-onboarding; sn-contacts-onboard-from-send-to-sign-exp=original; sn-27181-workspace-contacts-exp=original; sn-contacts-share-contact-edit-role-exp=original; redirects-after-signing-18d3ba178d1c43718d3ceface631ade3be0523a9-exp=original; _uetpidp=1757069662272%7Cem%3D790a9bf5ca402b553d162c6dfedc3f1e9415b3417ee7d857b3308319d21247c1; sith-scheduled-invites-exp=original; wrong-mouse-state-on-recipient-card-exp=experiment; pm-rearrange-exp=original; merged-doc-group-and-download-doc-with-certificate-exp=merge; reminder-defaults-exp=original; sn-share-dg-with-viewer-sender-roles-exp=original; _ga_MDTJN7SJVW=GS2.1.s1757069597$o1$g1$t1757069975$j60$l1$h1837740690; FPGSID=1.1757069600.1757069977.G-MDTJN7SJVW.PfWmBD4UBwO-5eQ6bSC6YA; _uetmidp=1757069662272%7Cfbd3627b-eca7-40ea-be30-2e3354863f35%7C7
"""
# Convert cookie string → dict
cookies = {}
for part in COOKIE_STRING.split(";"):
    if "=" in part:
        k, v = part.strip().split("=", 1)
        cookies[k] = v

headers = {
    "accept": "*/*",
    "accept-encoding": "gzip, deflate, br, zstd",
    "accept-language": "en-GB,en-US;q=0.9,en;q=0.8",
    "authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhcGlCZWFyZXJUb2tlbiI6IjEyODgyM2I1YmFhNDc3YTI4MTg4ZjM4NzU1NmEwYTI4ZGU1MTI2ZDlhZTRjNWQ1MGEyNGMwMTgzNWZlMjI1M2YzYWE0OGIyNGM4ZDc1M2ZiMTMwYjNiZDQ2YmEwM2Y3Nzg1Y2ExMmRhZGZkNzY4MWM4YmVjOTk3MDE0YjhmYTAwOjI0OTUyMzIwNDM5MjE0N2Y0ZDhjMTgxMTliNjJlMGQ1IiwidXNlck5hbWUiOiJiZjQzZTkwMGRjOTY5NjU0NmYxOGM1NGE0M2Y5Nzc1ODc1N2NiNzIxZTQ2Yjo2ZmQ1NThhMjRlOGU1MzU5Njc3NTQzOGIzNzRiNmFkZSIsInVzZXJJZCI6IjM3N2Q5ZTU1YTFmNjQ1M2NhMjQ2MWI4ZjQ5MzkzZmM2YThlNDFjMTMiLCJpc1BhaWQiOmZhbHNlLCJvcmlnaW5hbF9pYXQiOjE3NTcwNjk2NjI3MjMsImlzQWlyU2xhdGUiOnRydWUsImlzU1NPIjpmYWxzZSwiaWF0IjoxNzU3MDY5NjYyLCJleHAiOjE3NTcxNTYwNjJ9.iRSR0ACzvtBi0D4kYaLKmgPvW1mEadUDCCk7xdk7tB4",  # <-- your Bearer token
    "content-type": "application/json",
    "origin": "https://app.signnow.com",
    "referer": "https://app.signnow.com/api/documentgroup/5da1b89afc724d978fda32a73ff7baffa1c0d48c/groupinvite",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36",
    "x-csrf-token": "a2a7b7c09d7e914baa383e4a7076c37df429b22e2d008b9f863966560760f2cc"
}

# === Read recipients ===
with open(TXT_FILE, "r") as f:
    recipients = [line.strip() for line in f if line.strip()]

print(f"Loaded {len(recipients)} recipients.")

# === Send invites ===
url = f"https://app.signnow.com/api/documentgroup/{GROUP_ID}/groupinvite"

for email in recipients:
    payload = {
        "invite_steps": [
            {
                "order": 1,
                "invite_emails": [
                    {
                        "email": "nazmul.bd004@yahoo.com",
                        "subject": "fgfg",
                        "message": "dfggdf",
                        "expiration_days": 30,
                        "reminder": {
                            "remind_after": 0,
                            "remind_before": 0,
                            "remind_repeat": 0
                        }
                    }
                ],
                "invite_actions": [
                    {
                        "role_name": "Recipient 1",
                        "email": "nazmul.bd004@yahoo.com",
                        "action": "sign",
                        "document_id": "e0192c80210e40639c0438bad3424e2fa8d66d2c",
                        "allow_reassign": False,
                        "decline_by_signature": False,
                        "authentication": {
                            "type": None
                        }
                    }
                ],
                "invite_sms": []
            }
        ],
        "completion_emails": [
            {"email": "nazmul.bd004@yahoo.com"}
        ],
        "on_complete": "document_and_attachments",
        "cc": [
            "nazmul.bd004@aol.com"
        ],
        "sign_as_merged": True,
        "brand_id": "f403197bda9365ba4b30f8bc6046e4be6a4c3611",
        "client_timestamp": 1756925006
    }

    r = requests.post(url, headers=headers, cookies=cookies, json=payload)

    if r.status_code == 200:
        print(f"[✅ Sent] Invite sent to {email}")
    else:
        print(f"[❌ Error] {email} → {r.status_code}, {r.text}")

