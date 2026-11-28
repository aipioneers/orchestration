"""Billing and subscription router - Stripe integration."""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID

router = APIRouter()


@router.get("/subscriptions")
async def list_subscriptions():
    """List current user's subscriptions."""
    # TODO: Implement subscription listing
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Subscriptions not yet implemented"
    )


@router.post("/checkout")
async def create_checkout_session():
    """Create a Stripe checkout session for subscription."""
    # TODO: Implement Stripe checkout
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Checkout not yet implemented"
    )


@router.post("/portal")
async def create_billing_portal_session():
    """Create a Stripe billing portal session."""
    # TODO: Implement billing portal
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Billing portal not yet implemented"
    )


@router.post("/webhooks")
async def stripe_webhook():
    """Handle Stripe webhook events."""
    # TODO: Implement Stripe webhook handler
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Webhooks not yet implemented"
    )


@router.get("/usage/current")
async def get_current_usage():
    """Get current usage metrics for billing."""
    # TODO: Implement usage tracking
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Usage tracking not yet implemented"
    )
