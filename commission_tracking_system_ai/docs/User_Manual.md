# User Manual - Agent Commission Tracking System

## Table of Contents
1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [User Roles](#user-roles)
4. [Administrator Guide](#administrator-guide)
5. [Agent Guide](#agent-guide)
6. [Common Operations](#common-operations)
7. [Troubleshooting](#troubleshooting)

## Introduction

The Agent Commission Tracking System is a comprehensive platform designed to manage insurance agent performance, policy tracking, and automated commission calculations. This manual will guide you through all features and functionalities.

### System Requirements
- Modern web browser (Chrome, Firefox, Safari, Edge)
- Internet connection
- Screen resolution: 1366x768 or higher recommended

## Getting Started

### Accessing the System

1. Open your web browser
2. Navigate to: `http://localhost:8501` (or your deployed URL)
3. You will see the login screen

### Login Process

**Step 1:** Enter your username and password

![Login Screen]
- For administrators: Use your admin credentials
- For agents: Use credentials provided by your administrator

**Step 2:** Click the "🚀 Login" button

**Step 3:** Upon successful login you will be redirected to the home page

### Default Credentials (First Time Setup)
- **Username:** admin
- **Password:** admin123

**⚠️ IMPORTANT:** Change the default password after first login!

## User Roles

### Administrator
Administrators have full system access including:
- ✓ View all system metrics
- ✓ Create and manage agent profiles
- ✓ Configure commission rules
- ✓ View all policies across agents
- ✓ Mark commissions as paid
- ✓ Export all data types
- ✓ Access audit logs

### Agent
Agents have limited access to:
- ✓ View their own dashboard and metrics
- ✓ Create new policies
- ✓ View their own policies
- ✓ View their commission details
- ✓ Export their own data

## Administrator Guide

### 1. Agent Management

#### Creating a New Agent

**Navigation:** Agent Management → Add New Agent Tab

**Steps:**
1. Fill in **Account Information:**
   - Username (must be unique)
   - Email (must be valid format)
   - Password (minimum 6 characters)

2. Fill in **Personal Information:**
   - Full Name
   - Phone Number (optional)

3. Fill in **Location:**
   - Region (required)
   - Full Address (optional)

4. Set **Targets:**
   - Monthly Target (₹)
   - Quarterly Target (₹)
   - Annual Target (₹)

5. Click **"➕ Create Agent"**

**Success Indicator:** Green success message and confetti animation

#### Editing an Agent

**Navigation:** Agent Management → View Agents Tab

**Steps:**
1. Select the agent from the dropdown under "Edit Agent"
2. Modify the desired fields
3. Click **"💾 Update Agent"**

**Note:** You cannot change username or email after creation

### 2. Commission Rules Management

#### Creating a Commission Rule

**Navigation:** Commission Rules → Add New Rule Tab

**Steps:**
1. Enter **Rule Name** (descriptive name)
2. Select **Policy Type** (Life Health Vehicle Property)
3. Set **Premium Range:**
   - Minimum Premium (₹)
   - Maximum Premium (₹) - Leave 0 for unlimited
4. Set **Tenure Range:**
   - Minimum Tenure (months)
   - Maximum Tenure (months) - Leave 0 for unlimited
5. Configure **Commission Details:**
   - Commission Rate (%)
   - Flat Bonus (₹)
6. Set rule status (Active/Inactive)
7. Click **"➕ Create Rule"**

**Example Rule:**
```
Rule Name: Life Insurance - Premium
Policy Type: Life
Premium Range: ₹100000 - Unlimited
Tenure Range: 12 - Unlimited months
Commission Rate: 12%
Flat Bonus: ₹1000
Active: Yes
```

#### Understanding Commission Calculation

**Formula:**
```
Base Commission = (Premium × Rate%) + Flat Bonus
Tenure Multiplier = Based on policy duration
Final Commission = Base × Multiplier
```

**Tenure Multipliers:**
- 5+ years (60+ months): 1.2x
- 3-5 years (36-59 months): 1.1x
- 1-3 years (12-35 months): 1.0x
- < 1 year (< 12 months): 0.95x

**Example Calculation:**
```
Policy: ₹150000 premium 48 months tenure
Matching Rule: 12% rate + ₹1000 bonus
Base = (150000 × 0.12) + 1000 = ₹19000
Multiplier = 1.1x (48 months = 3-5 years)
Final = 19000 × 1.1 = ₹20900
```

#### Editing Commission Rules

**Navigation:** Commission Rules → View Rules Tab

**Steps:**
1. Select the rule to edit from the dropdown
2. Modify desired parameters
3. Click **"💾 Update Rule"**

**Important:** Updating a rule does not affect commissions already calculated

### 3. Admin Dashboard

**Navigation:** Admin Dashboard (sidebar)

The admin dashboard provides system-wide metrics:

**Key Metrics:**
- Total Agents / Active Agents
- Total Policies
- Total Premium Collected
- Commission Paid / Pending

**Charts:**
- Top Performing Agents (by commission)
- Policy Distribution by Type
- Regional Performance

**Actions:**
- Click on charts for detailed view
- Use filters to analyze specific periods

### 4. Paying Commissions

**Navigation:** Not directly in UI - use API or backend

**Process:**
1. Identify unpaid commissions
2. Prepare payment batch
3. Mark as paid with reference number

**API Endpoint:**
```
POST /api/commissions/pay
{
  "commission_ids": [1 2 3],
  "payment_reference": "PAY-2024-001"
}
```

### 5. Exporting Data

**Navigation:** Reports page

**Available Exports:**

**Commissions Report:**
1. Select agent filter (or "All Agents")
2. Choose format (Excel/CSV)
3. Click **"📥 Download Commissions Report"**

**Policies Report:**
1. Select agent filter (or "All Agents")
2. Choose format (Excel/CSV)
3. Click **"📥 Download Policies Report"**

**Agents Report (Admin Only):**
1. Choose format (Excel/CSV)
2. Click **"📥 Download Agents Report"**

**Use Cases:**
- Monthly performance reviews
- Quarterly audits
- Tax documentation
- Commission reconciliation

## Agent Guide

### 1. Agent Dashboard

**Navigation:** Agent Dashboard (sidebar)

Your dashboard shows:
- Total policies sold
- Total premium collected
- Total commission earned
- Pending vs. paid commission
- Monthly target achievement
- Recent policies
- Recent commissions

**Understanding Your Metrics:**

**Target Achievement:**
- Green (>80%): Exceeding expectations
- Yellow (50-80%): On track
- Red (<50%): Needs improvement

**Commission Status:**
- ✅ Paid: Already received
- ⏳ Pending: Awaiting payment

### 2. Creating a Policy

**Navigation:** Policy Management → Add New Policy Tab

**Steps:**
1. Enter **Policy Information:**
   - Policy Number (auto-generated if left empty)
   - Select Policy Type
   - Enter Premium Amount
   - Enter Tenure (in months)

2. Enter **Customer Information:**
   - Customer Name (required)
   - Customer Email (optional)
   - Customer Phone (optional)

3. Click **"➕ Create Policy"**

**What Happens Next:**
- Policy is saved to database
- Commission is automatically calculated
- You can view it in your dashboard immediately

**Tips:**
- Double-check premium amount (cannot be changed later)
- Ensure customer name is spelled correctly
- Save customer contact information for future reference

### 3. Viewing Your Policies

**Navigation:** Policy Management → View Policies Tab

You can see all your policies with:
- Policy number
- Type
- Customer name
- Premium amount
- Tenure
- Issue date

**Filtering:** Use the search and filter options to find specific policies

### 4. Tracking Your Commissions

**Navigation:** Agent Dashboard → Recent Commissions section

For each commission you can see:
- Associated policy ID
- Commission amount
- Payment status
- Calculation date

**Payment Timeline:**
- Commissions are typically paid monthly
- Check with your administrator for payment schedule

### 5. Exporting Your Data

**Navigation:** Reports page

As an agent you can export:
- Your commission history
- Your policy records

**Steps:**
1. Select desired report type
2. Choose format (Excel/CSV)
3. Click download button
4. Save file to your computer

**Use Cases:**
- Personal record keeping
- Tax filing
- Performance tracking

## Common Operations

### Changing Your Password

**Current Limitation:** Password changes must be done by administrator

**To Request Password Change:**
1. Contact your administrator
2. Provide your username
3. Administrator will reset and provide new temporary password
4. Login with new password

### Logout

**Steps:**
1. Click **"🚪 Logout"** button in sidebar
2. You will be redirected to login page

**Security Tip:** Always logout when using shared computers

### Viewing Audit Logs (Admin Only)

**Purpose:** Track all system activities for security and compliance

**Navigation:** Use API endpoint

**API Endpoint:**
```
GET /api/audit-logs?limit=100
```

**Logged Actions:**
- User logins
- Agent creation
- Policy creation
- Commission payments
- Rule changes

## Troubleshooting

### Login Issues

**Problem:** "Invalid username or password"
**Solution:**
- Check caps lock is off
- Verify username spelling
- Contact administrator for password reset

**Problem:** Cannot access certain pages
**Solution:**
- Verify you have correct permissions
- Admins can access all pages
- Agents have limited access

### Dashboard Not Loading

**Problem:** Dashboard shows loading or errors
**Solution:**
1. Refresh the page (F5)
2. Check internet connection
3. Logout and login again
4. Contact system administrator if persists

### Commission Calculation Issues

**Problem:** Commission amount seems incorrect
**Solution:**
1. Check which commission rule was applied
2. Verify rule parameters (rate bonus tenure multiplier)
3. Manually calculate to verify:
   - Base = (Premium × Rate%) + Bonus
   - Final = Base × Tenure Multiplier
4. Contact administrator if still incorrect

### Export Not Working

**Problem:** Download button doesn't work
**Solution:**
1. Check pop-up blocker settings
2. Try different browser
3. Verify you have data to export
4. Contact system administrator

### Policy Creation Failed

**Problem:** Error when creating policy
**Solution:**
- Verify all required fields are filled
- Check premium is positive number
- Ensure tenure is valid (1-600 months)
- Verify agent selection (if admin)

## Best Practices

### For Administrators

1. **Regular Backups:**
   - Export data weekly
   - Store exports securely

2. **Commission Rules:**
   - Review rules quarterly
   - Test changes before activation
   - Document rule changes

3. **Agent Management:**
   - Set realistic targets
   - Review performance monthly
   - Provide timely feedback

4. **Security:**
   - Enforce strong passwords
   - Regular audit log reviews
   - Limit admin access

### For Agents

1. **Policy Entry:**
   - Enter policies promptly
   - Double-check details before submission
   - Keep customer information updated

2. **Performance Tracking:**
   - Check dashboard daily
   - Monitor target achievement
   - Review commission calculations

3. **Record Keeping:**
   - Export data monthly
   - Keep copies of commission statements
   - Maintain customer records

4. **Communication:**
   - Report issues immediately
   - Ask questions about unclear rules
   - Provide feedback to administrators

## Support and Contact

### Technical Issues
- Check this manual first
- Review FAQ section
- Contact system administrator

### Feature Requests
- Submit through your administrator
- Provide detailed description
- Explain business value

### Training
- Review this manual thoroughly
- Practice with test data
- Ask administrator for guidance

## Appendix

### Keyboard Shortcuts

- **Ctrl + R / F5:** Refresh page
- **Ctrl + W:** Close tab
- **Ctrl + T:** New tab

### Glossary

- **Premium:** Amount paid by customer for insurance policy
- **Tenure:** Duration of policy in months
- **Commission:** Payment earned by agent for selling policy
- **KPI:** Key Performance Indicator
- **Multiplier:** Factor applied based on tenure
- **Rule:** Predefined calculation parameters

### API Reference

For developers and advanced users:
- API Documentation: http://localhost:8000/docs
- Backend GitHub: [link to repository]
- Report issues: [link to issues]

---

**Version:** 1.0.0  
**Last Updated:** 2024  
**Document Owner:** System Administrator

For questions or clarification contact your system administrator.
