@app.put(
    "/students/{student_id}/transfer",
    response_model=StudentResponse
)
def transfer_student(
    student_id: int,
    data: TransferClassRequest,
    db: Session = Depends(get_db)
):
    # Kiểm tra sinh viên
    student = (
        db.query(Student)
        .filter(Student.id == student_id)
        .first()
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Sinh viên không tồn tại"
        )

    # Kiểm tra lớp học
    target_classroom = (
        db.query(Classroom)
        .filter(Classroom.id == data.new_classroom_id)
        .first()
    )

    if target_classroom is None:
        raise HTTPException(
            status_code=404,
            detail="Lớp học không tồn tại"
        )

    # Kiểm tra trạng thái lớp
    if target_classroom.status != "OPEN":
        raise HTTPException(
            status_code=400,
            detail="Lớp học đã đóng"
        )

    # Đếm số sinh viên
    current_count = (
        db.query(Student)
        .filter(
            Student.classroom_id == data.new_classroom_id
        )
        .count()
    )

    # Kiểm tra sức chứa
    if current_count >= target_classroom.capacity:
        raise HTTPException(
            status_code=400,
            detail="Lớp học đã đủ sinh viên"
        )

    # Chuyển lớp
    student.classroom_id = data.new_classroom_id

    db.commit()
    db.refresh(student)

    return student