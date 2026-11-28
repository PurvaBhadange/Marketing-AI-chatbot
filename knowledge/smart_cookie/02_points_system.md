---
product: Smart Cookie
audience: student, teacher
topic: points_system_and_flow
source_doc: SmartCookie_Writeup_20251209_RK1.pdf
source_url: https://smartcookie.in/
status: VISION
sensitivity: public
---

# Smart Cookie Points Structure and Flow (Planned Architecture)

Under the Smart Cookie design specifications, the platform is designed around a multi-tier behavioral recognition model governed by rule engines configured by educational administrators.

### Planned Core Point Categories
1. **Green Points (Reward Points)**: Designed to be distributed by teachers to students to recognize academic performance, classroom participation, and extracurricular achievements.
2. **Blue Points (ThankQ Points)**: Planned for students to thank their teachers for special efforts, mentorship, and support. Parents are also planned to receive Blue Points to thank teachers.
3. **Brown Points**: Planned as referral or sponsor points granted for bringing new members or through brand sponsorships.
4. **Purple Points**: Designed to be allocated to parents so they can directly reward their children for achievements at home or school.
5. **Water Points**: Planned as utility points that can be purchased directly within the system.

*Note: These specific colored point classifications represent the platform's architectural vision and planned design. On the currently active live service (https://smartcookie.in/), recognition and student reward points are redeemed directly for merchant coupons and sponsor discount vouchers.*

### Planned Distribution Hierarchy
Under the system design, points are structured to flow through administrative levels:
1. **Cookie Admin**: Designed to allocate points to Group Admins representing clusters of institutions.
2. **Group Admin**: Planned to allocate point pools to individual School Admins.
3. **School Admin**: Designed to issue Green Points to teachers and Blue Points to students.
4. **Members**: If a member lacks sufficient points for a reward coupon, the architecture is planned to allow requesting points from a peer or friend on the platform.
