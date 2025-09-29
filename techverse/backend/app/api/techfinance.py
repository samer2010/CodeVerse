
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from decimal import Decimal

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.techfinance import (
    Wallet, Transaction, Investment, Portfolio, Loan, 
    CrowdfundingCampaign, CrowdfundingContribution,
    TransactionType, TransactionStatus, CurrencyType,
    InvestmentType, LoanStatus, RiskLevel
)
from app.schemas.techfinance import (
    WalletResponse, TransactionCreate, TransactionResponse,
    InvestmentCreate, InvestmentResponse, PortfolioResponse,
    LoanApplication, LoanResponse, CrowdfundingCampaignCreate,
    CrowdfundingCampaignResponse, ContributionCreate, ContributionResponse
)

router = APIRouter()

# Wallet Endpoints
@router.get("/wallet", response_model=WalletResponse)
async def get_wallet(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's wallet information"""
    wallet = db.query(Wallet).filter(Wallet.user_id == current_user.id).first()
    if not wallet:
        # Create wallet if it doesn't exist
        wallet = Wallet(user_id=current_user.id)
        db.add(wallet)
        db.commit()
        db.refresh(wallet)
    
    return wallet

@router.post("/wallet/deposit", response_model=TransactionResponse)
async def deposit_funds(
    deposit_data: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Deposit funds into wallet"""
    wallet = db.query(Wallet).filter(Wallet.user_id == current_user.id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    # Create transaction
    transaction = Transaction(
        wallet_id=wallet.id,
        user_id=current_user.id,
        transaction_id=f"DEP_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{current_user.id}",
        type=TransactionType.DEPOSIT,
        amount=deposit_data.amount,
        currency=deposit_data.currency,
        description=deposit_data.description,
        from_address=deposit_data.from_address,
        to_address=wallet.techcoin_address if deposit_data.currency == CurrencyType.TECHCOIN else None,
        status=TransactionStatus.PENDING
    )
    
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    
    # Process deposit (in real implementation, this would involve payment gateway)
    # For demo purposes, we'll mark it as completed immediately
    transaction.status = TransactionStatus.COMPLETED
    transaction.completed_at = datetime.utcnow()
    
    # Update wallet balance
    if deposit_data.currency == CurrencyType.TECHCOIN:
        wallet.techcoin_balance += deposit_data.amount
    elif deposit_data.currency == CurrencyType.FIAT:
        wallet.usd_balance += deposit_data.amount
    
    db.commit()
    
    return transaction

@router.post("/wallet/withdraw", response_model=TransactionResponse)
async def withdraw_funds(
    withdraw_data: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Withdraw funds from wallet"""
    wallet = db.query(Wallet).filter(Wallet.user_id == current_user.id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    # Check if wallet is locked
    if wallet.is_locked:
        raise HTTPException(status_code=400, detail="Wallet is locked")
    
    # Check sufficient balance
    if withdraw_data.currency == CurrencyType.TECHCOIN:
        if wallet.techcoin_balance < withdraw_data.amount:
            raise HTTPException(status_code=400, detail="Insufficient TechCoin balance")
    elif withdraw_data.currency == CurrencyType.FIAT:
        if wallet.usd_balance < withdraw_data.amount:
            raise HTTPException(status_code=400, detail="Insufficient USD balance")
    
    # Check withdrawal limit
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_withdrawals = db.query(Transaction).filter(
        Transaction.user_id == current_user.id,
        Transaction.type == TransactionType.WITHDRAWAL,
        Transaction.created_at >= today_start,
        Transaction.status == TransactionStatus.COMPLETED
    ).all()
    
    total_today_withdrawal = sum(txn.amount for txn in today_withdrawals)
    if total_today_withdrawal + withdraw_data.amount > wallet.withdrawal_limit_24h:
        raise HTTPException(status_code=400, detail="Daily withdrawal limit exceeded")
    
    # Create withdrawal transaction
    transaction = Transaction(
        wallet_id=wallet.id,
        user_id=current_user.id,
        transaction_id=f"WTH_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{current_user.id}",
        type=TransactionType.WITHDRAWAL,
        amount=withdraw_data.amount,
        currency=withdraw_data.currency,
        description=withdraw_data.description,
        from_address=wallet.techcoin_address if withdraw_data.currency == CurrencyType.TECHCOIN else None,
        to_address=withdraw_data.to_address,
        status=TransactionStatus.PENDING
    )
    
    db.add(transaction)
    db.commit()
    
    # Process withdrawal (in real implementation, this would involve payment gateway)
    transaction.status = TransactionStatus.COMPLETED
    transaction.completed_at = datetime.utcnow()
    
    # Update wallet balance
    if withdraw_data.currency == CurrencyType.TECHCOIN:
        wallet.techcoin_balance -= withdraw_data.amount
    elif withdraw_data.currency == CurrencyType.FIAT:
        wallet.usd_balance -= withdraw_data.amount
    
    db.commit()
    
    return transaction

# Investment Endpoints
@router.post("/investments", response_model=InvestmentResponse)
async def create_investment(
    investment_data: InvestmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new investment"""
    wallet = db.query(Wallet).filter(Wallet.user_id == current_user.id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    # Check sufficient balance
    if investment_data.currency == CurrencyType.TECHCOIN:
        if wallet.techcoin_balance < investment_data.initial_amount:
            raise HTTPException(status_code=400, detail="Insufficient TechCoin balance")
    elif investment_data.currency == CurrencyType.FIAT:
        if wallet.usd_balance < investment_data.initial_amount:
            raise HTTPException(status_code=400, detail="Insufficient USD balance")
    
    # Create investment
    investment = Investment(
        wallet_id=wallet.id,
        user_id=current_user.id,
        investment_id=f"INV_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{current_user.id}",
        type=investment_data.type,
        asset_name=investment_data.asset_name,
        asset_symbol=investment_data.asset_symbol,
        initial_amount=investment_data.initial_amount,
        current_value=investment_data.initial_amount,  # Initially same as investment
        currency=investment_data.currency,
        investment_date=datetime.utcnow(),
        risk_level=investment_data.risk_level or RiskLevel.MEDIUM,
        is_active=True
    )
    
    db.add(investment)
    
    # Deduct amount from wallet
    if investment_data.currency == CurrencyType.TECHCOIN:
        wallet.techcoin_balance -= investment_data.initial_amount
    elif investment_data.currency == CurrencyType.FIAT:
        wallet.usd_balance -= investment_data.initial_amount
    
    db.commit()
    db.refresh(investment)
    
    return investment

@router.get("/investments", response_model=List[InvestmentResponse])
async def get_investments(
    skip: int = 0,
    limit: int = 100,
    type: Optional[InvestmentType] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's investments"""
    query = db.query(Investment).filter(Investment.user_id == current_user.id)
    
    if type:
        query = query.filter(Investment.type == type)
    
    investments = query.offset(skip).limit(limit).all()
    return investments

@router.get("/investments/{investment_id}", response_model=InvestmentResponse)
async def get_investment(
    investment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific investment details"""
    investment = db.query(Investment).filter(
        Investment.id == investment_id,
        Investment.user_id == current_user.id
    ).first()
    
    if not investment:
        raise HTTPException(status_code=404, detail="Investment not found")
    
    return investment

# Portfolio Endpoints
@router.get("/portfolio", response_model=PortfolioResponse)
async def get_portfolio(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's portfolio"""
    portfolio = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).first()
    
    if not portfolio:
        # Create portfolio if it doesn't exist
        portfolio = Portfolio(user_id=current_user.id)
        db.add(portfolio)
        db.commit()
        db.refresh(portfolio)
    
    # Calculate portfolio metrics
    investments = db.query(Investment).filter(
        Investment.user_id == current_user.id,
        Investment.is_active == True
    ).all()
    
    total_value = sum(inv.current_value for inv in investments)
    initial_capital = sum(inv.initial_amount for inv in investments)
    current_profit_loss = total_value - initial_capital
    profit_loss_percentage = (current_profit_loss / initial_capital * 100) if initial_capital > 0 else 0
    
    portfolio.total_value = total_value
    portfolio.initial_capital = initial_capital
    portfolio.current_profit_loss = current_profit_loss
    portfolio.profit_loss_percentage = profit_loss_percentage
    
    # Calculate asset allocation
    asset_allocation = {}
    for inv in investments:
        asset_type = inv.type.value
        if asset_type not in asset_allocation:
            asset_allocation[asset_type] = 0
        asset_allocation[asset_type] += float(inv.current_value)
    
    portfolio.asset_allocation = asset_allocation
    db.commit()
    
    return portfolio

# Loan Endpoints
@router.post("/loans/apply", response_model=LoanResponse)
async def apply_for_loan(
    loan_application: LoanApplication,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Apply for a loan"""
    wallet = db.query(Wallet).filter(Wallet.user_id == current_user.id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    # Calculate monthly payment
    monthly_payment = calculate_loan_payment(
        loan_application.principal_amount,
        loan_application.interest_rate,
        loan_application.term_months
    )
    
    total_interest = monthly_payment * loan_application.term_months - loan_application.principal_amount
    total_amount_due = monthly_payment * loan_application.term_months
    
    # Create loan application
    loan = Loan(
        wallet_id=wallet.id,
        user_id=current_user.id,
        loan_id=f"LOAN_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{current_user.id}",
        principal_amount=loan_application.principal_amount,
        interest_rate=loan_application.interest_rate,
        term_months=loan_application.term_months,
        monthly_payment=monthly_payment,
        total_interest=total_interest,
        total_amount_due=total_amount_due,
        status=LoanStatus.PENDING,
        application_date=datetime.utcnow(),
        collateral_type=loan_application.collateral_type,
        collateral_value=loan_application.collateral_value,
        collateral_details=loan_application.collateral_details,
        credit_score=loan_application.credit_score or 650  # Default score
    )
    
    db.add(loan)
    db.commit()
    db.refresh(loan)
    
    return loan

@router.get("/loans", response_model=List[LoanResponse])
async def get_loans(
    skip: int = 0,
    limit: int = 100,
    status: Optional[LoanStatus] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's loans"""
    query = db.query(Loan).filter(Loan.user_id == current_user.id)
    
    if status:
        query = query.filter(Loan.status == status)
    
    loans = query.offset(skip).limit(limit).all()
    return loans

# Crowdfunding Endpoints
@router.post("/crowdfunding/campaigns", response_model=CrowdfundingCampaignResponse)
async def create_crowdfunding_campaign(
    campaign_data: CrowdfundingCampaignCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a crowdfunding campaign"""
    campaign = CrowdfundingCampaign(
        creator_id=current_user.id,
        project_id=campaign_data.project_id,
        campaign_id=f"CF_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{current_user.id}",
        title=campaign_data.title,
        description=campaign_data.description,
        category=campaign_data.category,
        tags=campaign_data.tags or [],
        funding_goal=campaign_data.funding_goal,
        currency=campaign_data.currency or CurrencyType.TECHCOIN,
        min_contribution=campaign_data.min_contribution or Decimal('0.00000000'),
        max_contribution=campaign_data.max_contribution,
        status="draft",
        start_date=campaign_data.start_date,
        end_date=campaign_data.end_date,
        rewards=campaign_data.rewards or [],
        cover_image_url=campaign_data.cover_image_url,
        video_url=campaign_data.video_url
    )
    
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    
    return campaign

@router.get("/crowdfunding/campaigns", response_model=List[CrowdfundingCampaignResponse])
async def get_crowdfunding_campaigns(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get crowdfunding campaigns"""
    query = db.query(CrowdfundingCampaign).filter(CrowdfundingCampaign.status != "draft")
    
    if category:
        query = query.filter(CrowdfundingCampaign.category == category)
    if status:
        query = query.filter(CrowdfundingCampaign.status == status)
    
    campaigns = query.offset(skip).limit(limit).all()
    return campaigns

@router.post("/crowdfunding/contribute", response_model=ContributionResponse)
async def contribute_to_campaign(
    contribution_data: ContributionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Contribute to a crowdfunding campaign"""
    campaign = db.query(CrowdfundingCampaign).filter(
        CrowdfundingCampaign.id == contribution_data.campaign_id,
        CrowdfundingCampaign.status == "active"
    ).first()
    
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found or not active")
    
    wallet = db.query(Wallet).filter(Wallet.user_id == current_user.id).first()
    if not wallet:
        raise HTTPException(status_code=404, detail="Wallet not found")
    
    # Check contribution limits
    if contribution_data.amount < campaign.min_contribution:
        raise HTTPException(status_code=400, detail="Contribution below minimum")
    
    if campaign.max_contribution and contribution_data.amount > campaign.max_contribution:
        raise HTTPException(status_code=400, detail="Contribution above maximum")
    
    # Check wallet balance
    if campaign.currency == CurrencyType.TECHCOIN:
        if wallet.techcoin_balance < contribution_data.amount:
            raise HTTPException(status_code=400, detail="Insufficient TechCoin balance")
    elif campaign.currency == CurrencyType.FIAT:
        if wallet.usd_balance < contribution_data.amount:
            raise HTTPException(status_code=400, detail="Insufficient USD balance")
    
    # Create contribution
    contribution = CrowdfundingContribution(
        campaign_id=campaign.id,
        contributor_id=current_user.id,
        contribution_id=f"CONT_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{current_user.id}",
        amount=contribution_data.amount,
        currency=campaign.currency,
        is_anonymous=contribution_data.is_anonymous or False,
        show_amount=contribution_data.show_amount or True,
        message=contribution_data.message,
        selected_reward=contribution_data.selected_reward
    )
    
    db.add(contribution)
    
    # Update campaign stats
    campaign.current_amount += contribution_data.amount
    campaign.backers_count += 1
    campaign.progress_percentage = float((campaign.current_amount / campaign.funding_goal) * 100)
    
    # Check if funding goal reached
    if campaign.current_amount >= campaign.funding_goal:
        campaign.status = "successful"
    
    # Deduct from wallet
    if campaign.currency == CurrencyType.TECHCOIN:
        wallet.techcoin_balance -= contribution_data.amount
    elif campaign.currency == CurrencyType.FIAT:
        wallet.usd_balance -= contribution_data.amount
    
    db.commit()
    db.refresh(contribution)
    
    return contribution

# Helper functions
def calculate_loan_payment(principal: Decimal, annual_rate: float, term_months: int) -> Decimal:
    """Calculate monthly loan payment using amortization formula"""
    if term_months == 0:
        return Decimal('0')
    
    monthly_rate = Decimal(str(annual_rate)) / Decimal('12') / Decimal('100')
    
    if monthly_rate == Decimal('0'):
        return principal / Decimal(str(term_months))
    
    # Amortization formula: P * (r(1+r)^n) / ((1+r)^n - 1)
    rate_factor = (1 + monthly_rate) ** term_months
    monthly_payment = principal * (monthly_rate * rate_factor) / (rate_factor - 1)
    
    return monthly_payment

def calculate_portfolio_metrics(investments: List[Investment]) -> dict:
    """Calculate portfolio performance metrics"""
    if not investments:
        return {
            'total_value': Decimal('0'),
            'initial_capital': Decimal('0'),
            'current_profit_loss': Decimal('0'),
            'profit_loss_percentage': 0.0,
            'average_roi': 0.0
        }
    
    total_value = sum(inv.current_value for inv in investments)
    initial_capital = sum(inv.initial_amount for inv in investments)
    current_profit_loss = total_value - initial_capital
    profit_loss_percentage = float((current_profit_loss / initial_capital * 100)) if initial_capital > 0 else 0.0
    
    # Calculate weighted average ROI
    total_roi = 0.0
    total_weight = 0.0
    
    for inv in investments:
        if inv.initial_amount > 0:
            roi = float((inv.current_value - inv.initial_amount) / inv.initial_amount * 100)
            weight = float(inv.initial_amount / initial_capital)
            total_roi += roi * weight
            total_weight += weight
    
    average_roi = total_roi / total_weight if total_weight > 0 else 0.0
    
    return {
        'total_value': total_value,
        'initial_capital': initial_capital,
        'current_profit_loss': current_profit_loss,
        'profit_loss_percentage': profit_loss_percentage,
        'average_roi': average_roi
    }

def assess_credit_score(user: User, db: Session) -> int:
    """Assess user's credit score based on various factors"""
    base_score = 650  # Starting score
    
    # Factor 1: Account age (max +100 points)
    account_age_days = (datetime.utcnow() - user.created_at).days
    age_score = min(account_age_days / 365 * 10, 100)  # +10 points per year, max 100
    
    # Factor 2: Transaction history (max +150 points)
    transactions = db.query(Transaction).filter(
        Transaction.user_id == user.id,
        Transaction.status == TransactionStatus.COMPLETED
    ).count()
    transaction_score = min(transactions * 0.5, 150)  # +0.5 points per transaction
    
    # Factor 3: Loan repayment history (max +100 points)
    paid_loans = db.query(Loan).filter(
        Loan.user_id == user.id,
        Loan.status == LoanStatus.PAID
    ).count()
    loan_score = paid_loans * 20  # +20 points per successfully paid loan
    
    # Factor 4: Investment activity (max +100 points)
    active_investments = db.query(Investment).filter(
        Investment.user_id == user.id,
        Investment.is_active == True
    ).count()
    investment_score = active_investments * 10  # +10 points per active investment
    
    total_score = base_score + age_score + transaction_score + loan_score + investment_score
    
    # Cap at 850 (excellent credit)
    return min(int(total_score), 850)

# Analytics endpoints
@router.get("/analytics/portfolio")
async def get_portfolio_analytics(
    period: str = Query("monthly", regex="^(daily|weekly|monthly|quarterly|yearly)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed portfolio analytics"""
    portfolio = db.query(Portfolio).filter(Portfolio.user_id == current_user.id).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    investments = db.query(Investment).filter(
        Investment.user_id == current_user.id,
        Investment.is_active == True
    ).all()
    
    metrics = calculate_portfolio_metrics(investments)
    
    # Calculate asset allocation
    asset_allocation = {}
    for inv in investments:
        asset_type = inv.type.value
        if asset_type not in asset_allocation:
            asset_allocation[asset_type] = 0.0
        asset_allocation[asset_type] += float(inv.current_value)
    
    # Calculate performance by period (simplified)
    performance_data = {
        "period": period,
        "total_return": metrics['current_profit_loss'],
        "return_percentage": metrics['profit_loss_percentage'],
        "average_roi": metrics['average_roi'],
        "asset_allocation": asset_allocation,
        "risk_level": portfolio.portfolio_risk.value,
        "recommendations": generate_investment_recommendations(investments, metrics)
    }
    
    return performance_data

@router.get("/analytics/credit-score")
async def get_credit_score(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's credit score"""
    credit_score = assess_credit_score(current_user, db)
    
    # Determine credit rating
    if credit_score >= 800:
        rating = "Excellent"
    elif credit_score >= 740:
        rating = "Very Good"
    elif credit_score >= 670:
        rating = "Good"
    elif credit_score >= 580:
        rating = "Fair"
    else:
        rating = "Poor"
    
    return {
        "credit_score": credit_score,
        "rating": rating,
        "factors": {
            "account_age": "Positive",
            "transaction_history": "Positive",
            "loan_history": "Positive" if credit_score > 700 else "Needs Improvement",
            "investment_activity": "Positive" if credit_score > 650 else "Could be Better"
        }
    }

def generate_investment_recommendations(investments: List[Investment], metrics: dict) -> List[str]:
    """Generate personalized investment recommendations"""
    recommendations = []
    
    if not investments:
        recommendations.append("Consider starting with low-risk investments to build your portfolio.")
        return recommendations
    
    # Check diversification
    if len(investments) < 3:
        recommendations.append("Diversify your portfolio by investing in different asset classes.")
    
    # Check risk level
    high_risk_count = sum(1 for inv in investments if inv.risk_level == RiskLevel.HIGH or inv.risk_level == RiskLevel.VERY_HIGH)
    if high_risk_count > len(investments) * 0.3:  # More than 30% high risk
        recommendations.append("Consider rebalancing your portfolio to reduce high-risk exposure.")
    
    # Check performance
    if metrics['profit_loss_percentage'] < 0:
        recommendations.append("Review underperforming investments and consider reallocation.")
    elif metrics['profit_loss_percentage'] > 20:
        recommendations.append("Consider taking some profits from well-performing investments.")
    
    # Check for new opportunities
    recommendations.append("Explore emerging technologies and sustainable investments for growth.")
    
    return recommendations