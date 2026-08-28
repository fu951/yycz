"""ORM 模型统一导出，确保 Base.metadata 感知全部模型。"""
from app.models.user import Attachment, Role, User, UserRole
from app.models.scenic import ScenicArea, ScenicAuthMaterial, ScenicResource
from app.models.creation import Creation, CreationComment, CreationSupport
from app.models.project import Project, ProjectPlan, ProjectSession, ProjectStage
from app.models.trade import Order, OrderTicket, Payment, Refund, Review
from app.models.settlement import Contract, Settlement, SettlementRecord
from app.models.system import AuditRecord, EvidenceRecord, Notification, OperationLog, OrgAuthMaterial, UserBenefit
from app.models.community import CommunityComment, CommunityLike, CommunityPost
from app.models.social import Friendship, Message
from app.models.moderation import BlockedUser, Report

__all__ = [
    "Attachment", "Role", "User", "UserRole",
    "ScenicArea", "ScenicAuthMaterial", "ScenicResource",
    "Creation", "CreationComment", "CreationSupport",
    "Project", "ProjectPlan", "ProjectSession", "ProjectStage",
    "Order", "OrderTicket", "Payment", "Refund", "Review",
    "Contract", "Settlement", "SettlementRecord",
    "AuditRecord", "EvidenceRecord", "Notification", "OperationLog", "OrgAuthMaterial", "UserBenefit",
    "CommunityPost", "CommunityLike", "CommunityComment",
    "Friendship", "Message",
    "Report", "BlockedUser",
]
