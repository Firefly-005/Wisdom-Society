from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.core.security import get_password_hash
from app.models.base import Base
from app.models.user import User
from app.models.club import Club
from app.models.member import Member
from app.models.event import Event
from app.models.checkin import Checkin
from datetime import datetime, timedelta
import hashlib


def seed_database():
    # 创建表
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # 检查是否已有数据
        if db.query(User).count() > 0:
            print("数据库已有数据，跳过初始化")
            return

        print("正在填充演示数据...")

        # 创建用户
        users = [
            User(
                username="zhangwei",
                email="zhangwei@example.com",
                hashed_password=get_password_hash("123456"),
                full_name="张伟",
                role="student",
                is_active=True
            ),
            User(
                username="liping",
                email="liping@example.com",
                hashed_password=get_password_hash("123456"),
                full_name="李萍",
                role="teacher",
                is_active=True
            ),
            User(
                username="wangqiang",
                email="wangqiang@example.com",
                hashed_password=get_password_hash("123456"),
                full_name="王强",
                role="student",
                is_active=True
            ),
        ]
        db.add_all(users)
        db.flush()
        print(f"  ✅ 创建 {len(users)} 个用户")

        # 创建社团
        club = Club(
            name="计算机协会",
            description="致力于提高同学们编程能力的学术科技社团",
            category="学术科技",
            president_id=users[0].id
        )
        db.add(club)
        db.flush()
        print(f"  ✅ 创建社团: {club.name}")

        # 添加成员
        members = [
            Member(user_id=users[0].id, club_id=club.id, role="president", status="approved"),
            Member(user_id=users[1].id, club_id=club.id, role="member", status="approved"),
            Member(user_id=users[2].id, club_id=club.id, role="member", status="approved"),
        ]
        db.add_all(members)
        db.flush()
        print(f"  ✅ 添加 {len(members)} 个成员")

        # 创建活动
        now = datetime.now()
        events = [
            Event(
                club_id=club.id,
                title="Python编程入门讲座",
                description="面向新手的Python编程入门课程",
                location="教学楼A101",
                start_time=now + timedelta(days=3),
                end_time=now + timedelta(days=3, hours=2),
                max_participants=50,
                status="published"
            ),
            Event(
                club_id=club.id,
                title="算法竞赛经验分享会",
                description="省赛获奖选手分享经验",
                location="图书馆报告厅",
                start_time=now + timedelta(days=7),
                end_time=now + timedelta(days=7, hours=2),
                max_participants=100,
                status="published"
            ),
        ]
        db.add_all(events)
        db.flush()

        # 生成签到码
        for event in events:
            event.checkin_code = hashlib.md5(f"{event.id}:{event.club_id}:{now.timestamp()}".encode()).hexdigest()[:16]

        db.commit()

        print("\n" + "=" * 50)
        print("🎉 数据库初始化成功！")
        print("=" * 50)
        print("\n📊 测试账号：")
        print("   用户名: zhangwei / 密码: 123456 (社长)")
        print("   用户名: liping / 密码: 123456 (成员)")
        print("   用户名: wangqiang / 密码: 123456 (成员)")
        print("\n🔗 启动服务后访问: http://localhost:8000/docs")

    except Exception as e:
        db.rollback()
        print(f"\n❌ 初始化失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()