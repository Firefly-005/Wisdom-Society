from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.points import PointsRecord
from datetime import datetime, timedelta
import random


class LotteryService:
    @staticmethod
    def signin_bonus(db: Session, user_id: str):
        base_points = 5

        yesterday = datetime.now() - timedelta(days=1)
        yesterday_signin = db.query(PointsRecord).filter(
            PointsRecord.user_id == user_id,
            PointsRecord.created_at >= yesterday,
            PointsRecord.reason == "signin"
        ).first()

        bonus = 3 if yesterday_signin else 0
        total_gained = base_points + bonus

        record = PointsRecord(
            user_id=user_id,
            points=total_gained,
            reason="signin",
            description=f"签到获得{total_gained}积分"
        )
        db.add(record)
        db.commit()

        total_points = db.query(PointsRecord).filter(
            PointsRecord.user_id == user_id
        ).with_entities(func.sum(PointsRecord.points)).scalar() or 0

        return {"points_gained": total_gained, "total_points": total_points}

    @staticmethod
    def lottery_draw(db: Session, user_id: str):
        prizes = [
            {"name": "10积分", "value": 10, "prob": 0.3},
            {"name": "5积分", "value": 5, "prob": 0.4},
            {"name": "2积分", "value": 2, "prob": 0.2},
            {"name": "谢谢参与", "value": 0, "prob": 0.1},
        ]

        rand = random.random()
        cumulative = 0
        prize = prizes[0]
        for p in prizes:
            cumulative += p["prob"]
            if rand <= cumulative:
                prize = p
                break

        if prize["value"] > 0:
            record = PointsRecord(
                user_id=user_id,
                points=prize["value"],
                reason="lottery",
                description=f"抽中获得{prize['name']}"
            )
            db.add(record)
            db.commit()

        total_points = db.query(PointsRecord).filter(
            PointsRecord.user_id == user_id
        ).with_entities(func.sum(PointsRecord.points)).scalar() or 0

        return {"prize_name": prize["name"], "points_gained": prize["value"], "total_points": total_points}

    @staticmethod
    def get_points(db: Session, user_id: str):
        total = db.query(PointsRecord).filter(
            PointsRecord.user_id == user_id
        ).with_entities(func.sum(PointsRecord.points)).scalar() or 0
        return total