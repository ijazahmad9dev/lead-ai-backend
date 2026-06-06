# LinkedIn API Service Guide

This document explains how the LinkedIn API service is integrated and functions within the **CustomizeGPT** AI Sales Assistant.

## Overview

The LinkedIn service allows the AI agent to fetch real-time profile data and recent activity from LinkedIn. This information is used to personalize sales outreach and provide contextually relevant responses based on a lead's professional background.

## 🛠️ Configuration

The service uses the [LinkedIn Data API](https://rapidapi.com/intelligence-systems-intelligence-systems-default/api/linkedin-data-api) via **RapidAPI**.

### Environment Variables

Add the following to your `.env` file:

```env
RAPIDAPI_KEY="your-rapidapi-key"
RAPIDAPI_HOST="linkedin-data-api.p.rapidapi.com"
```

## 🚀 Technical Implementation

The implementation is located in `app/services/linkedin_service.py`.

### 1. URL Parsing (`extract_profile_id`)
The service includes a helper function to extract the unique LinkedIn profile ID from a standard URL.
- **Supports**: 
  - `https://www.linkedin.com/in/username/`
  - `https://www.linkedin.com/company/companyname/`

### 2. Data Fetching (`fetch_linkedin_data`)
This is the core tool exposed to the LangChain agent.
- **Endpoint**: `/activities/people` (Fetches recent posts/activities).
- **Parameters**: 
  - `profile_id`: Extracted from the URL.
  - `count`: Defaults to 10 activities.
- **Logic**: It makes a secure HTTPS connection to RapidAPI, retrieves the JSON data, and formats it for the LLM to consume.

## 🤖 Agent Integration

The LinkedIn service is registered as a tool in `app/services/tools_service.py` and is dynamically added to the AI agent's toolset when a LinkedIn URL is provided or when the lead source is identified as LinkedIn.

### Example Workflow
1. **User Query**: "Research this person: https://linkedin.com/in/johndoe"
2. **Agent Strategy**: Recognizes the LinkedIn URL and decides to use the `fetch_linkedin_data` tool.
3. **Tool Execution**:
   - `extract_profile_id` extracts `johndoe`.
   - `fetch_linkedin_data` calls RapidAPI and gets John's latest posts.
4. **Response**: The AI summarizes John's professional interests and recent activities to help the user craft a personalized message.

## ⚠️ Troubleshooting

- **"Could not extract profile ID"**: Ensure the URL follows the standard `linkedin.com/in/...` format.
- **"Failed to fetch LinkedIn data"**: Check your RapidAPI quota and ensure your `RAPIDAPI_KEY` is correct.
- **Empty results**: If the profile is private or has no public activity, the API may return limited data.

---
*For more details on the overall system architecture, see the [SystemArchitecture.md](file:///home/hp/Desktop/Workplace/CustomizeGPT/SystemArchitecture.md) or [TECHNICAL_WALKTHROUGH.md](file:///home/hp/Desktop/Workplace/CustomizeGPT/TECHNICAL_WALKTHROUGH.md).*
