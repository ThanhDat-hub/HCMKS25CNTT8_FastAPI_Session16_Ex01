# ================== PHẦN 1: BÁO CÁO LỖI ==================

# Lỗi 1: Quan hệ 1 - N (Department ↔ Student)
# Dòng sai:
# students = relationship("Student", back_populates="department_id")
# Nguyên nhân:
# back_populates phải trỏ tới relationship bên kia (department),
# không phải cột department_id
# Cách sửa:
# students = relationship("Student", back_populates="department")


# Lỗi 2: Quan hệ 1 - 1 (Student ↔ Profile)
# Dòng sai:
# profile = relationship("Profile", back_populates="student")
# Nguyên nhân:
# Thiếu uselist=False → bị hiểu thành 1-N
# Cách sửa:
# profile = relationship("Profile", back_populates="student", uselist=False)
# + thêm unique=True ở student_id


# Lỗi 3: Quan hệ N - N (Student ↔ Course)
# Dòng sai:
# courses = relationship("Course", back_populates="students")
# students = relationship("Student", back_populates="courses")
# Nguyên nhân:
# Thiếu secondary → SQLAlchemy không biết bảng trung gian
# Cách sửa:
# thêm secondary=student_course


# ================== PHẦN 2: CODE ĐÃ SỬA ==================

from sqlalchemy import Column, Integer, String, ForeignKey, Table, create_engine
from sqlalchemy.orm import relationship, sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Bảng trung gian N-N
student_course = Table(
    "student_course",
    Base.metadata,
    Column("student_id", Integer, ForeignKey("students.id"), primary_key=True),
    Column("course_id", Integer, ForeignKey("courses.id"), primary_key=True)
)

class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)

    # 1 - N (đã sửa đúng)
    students = relationship("Student", back_populates="department")


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)

    # FK
    department_id = Column(Integer, ForeignKey("departments.id"))
    department = relationship("Department", back_populates="students")

    # 1 - 1 (đã sửa)
    profile = relationship("Profile", back_populates="student", uselist=False)

    # N - N (đã sửa)
    courses = relationship("Course", secondary=student_course, back_populates="students")


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True)
    bio = Column(String(255))

    # unique đảm bảo 1-1
    student_id = Column(Integer, ForeignKey("students.id"), unique=True)
    student = relationship("Student", back_populates="profile")


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True)
    title = Column(String(100), nullable=False)

    # N - N (đã sửa)
    students = relationship("Student", secondary=student_course, back_populates="courses")


# Tạo DB
if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("Đã tạo database thành công!")