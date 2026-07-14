# PHẦN 1: BÁO CÁO LỖI
# Lỗi 1: Thêm sinh viên vào lớp không tồn tại
# Dữ liệu test
# {
#     "student_code": "SV003",
#     "full_name": "Lê Văn C",
#     "class_id": 99
# }
# Kết quả thực tế: Thêm thành công.
# Kết quả mong đợi: Báo lỗi "Lớp học không tồn tại".
# Nguyên nhân: Chưa kiểm tra classroom có tồn tại hay không.
# Code sửa:
# if classroom is None:
#     raise HTTPException(
#         status_code=404,
#         detail="Lớp học không tồn tại"
#     )
# Lỗi 2: Kiểm tra số lượng sinh viên sai
# Dữ liệu test: Lớp có max_students = 2, đã có 2 sinh viên, tiếp tục thêm sinh viên mới.
# Kết quả thực tế: Vẫn thêm thành công.
# Kết quả mong đợi: Báo lỗi "Lớp học đã đủ số lượng".
# Nguyên nhân: Dùng > thay vì >=.
# Code sửa:
# if len(current_students) >= classroom["max_students"]:
#     raise HTTPException(
#         status_code=400,
#         detail="Lớp học đã đủ số lượng"
#     )
# Lỗi 3: Kiểm tra trùng mã sinh viên chưa đúng
# Dữ liệu test: Thêm sinh viên có student_code = "SV001" nhưng khác class_id.
# Kết quả thực tế: Vẫn thêm thành công.
# Kết quả mong đợi: Báo lỗi "Mã sinh viên đã tồn tại".
# Nguyên nhân: Chỉ kiểm tra trùng mã trong cùng một lớp, trong khi yêu cầu là không được trùng trong toàn hệ thống.
# Code sửa:
# duplicated_student = next(
#     (
#         student
#         for student in students
#         if student["student_code"] == student_data.student_code
#     ),
#     None
# )

# PHẦN 2: SOURCE CODE ĐÃ SỬA
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()


class StudentCreate(BaseModel):
    student_code: str
    full_name: str
    class_id: int


classrooms = [
    {
        "id": 1,
        "name": "FastAPI Basic",
        "max_students": 2,
        "status": "OPEN"
    },
    {
        "id": 2,
        "name": "Python Foundation",
        "max_students": 3,
        "status": "CLOSED"
    }
]


students = [
    {
        "id": 1,
        "student_code": "SV001",
        "full_name": "Nguyễn Văn An",
        "class_id": 1
    },
    {
        "id": 2,
        "student_code": "SV002",
        "full_name": "Trần Minh Bình",
        "class_id": 1
    }
]


@app.get("/classrooms")
def get_classrooms():
    return classrooms


@app.get("/students")
def get_students():
    return students


@app.post(
    "/students",
    status_code=status.HTTP_201_CREATED
)
def create_student(student_data: StudentCreate):

    classroom = next(
        (
            classroom
            for classroom in classrooms
            if classroom["id"] == student_data.class_id
        ),
        None
    )

    if classroom is None:
        raise HTTPException(
            status_code=404,
            detail="Lớp học không tồn tại"
        )

    if classroom["status"] == "CLOSED":
        raise HTTPException(
            status_code=400,
            detail="Lớp học đã đóng"
        )

    current_students = [
        student
        for student in students
        if student["class_id"] == student_data.class_id
    ]

    if len(current_students) >= classroom["max_students"]:
        raise HTTPException(
            status_code=400,
            detail="Lớp học đã đủ số lượng"
        )

    duplicated_student = next(
        (
            student
            for student in students
            if student["student_code"] == student_data.student_code
        ),
        None
    )

    if duplicated_student:
        raise HTTPException(
            status_code=409,
            detail="Mã sinh viên đã tồn tại"
        )

    new_student = {
        "id": len(students) + 1,
        "student_code": student_data.student_code,
        "full_name": student_data.full_name,
        "class_id": student_data.class_id
    }

    students.append(new_student)

    return new_student