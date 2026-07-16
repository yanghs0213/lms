import pymysql

try:
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="class1234",
        database="lms",
        charset="utf8"
    )

    cursor = conn.cursor()

    while True:

        # 영문자는 대문자로 변경
        student_id = input("학생 아이디(q/Q 종료) : ").upper()

        if student_id == "Q":
            break

        # 학생 존재 여부 확인
        sql = """
        SELECT *
        FROM student
        WHERE id=%s
        """

        cursor.execute(sql, (student_id,))

        # 조회 결과가 없으면(NULL이면) 반환값은 None, 있으면 튜플(tuple) 하나를 반환한다.
        if cursor.fetchone() is None:
            print("존재하지 않는 학생입니다.")
            continue

        # 입력할 학생의 오늘 출석 정보 조회
        # 없으면 None, 있다면 출석은 이미 되었고 퇴실 여부만 이후에 확인을 하면되니 "leave_time"값만 조회
        # leave_time은 시간이 나오거나 null이 나오거나
        sql = """
        SELECT leave_time
        FROM attendance
        WHERE id=%s AND attend_date=CURDATE()
        """

        cursor.execute(sql, (student_id,))
        result = cursor.fetchone()

        # ------------------------------------------------------------
        # result 결과셋이 없거나,  --> 입실처리
        # leave_time컬럼 값이 있거나(퇴실 시간 나옴), --> 퇴실처리 
        # leave_time컬럼 값이 있지만 값이 null 이거나 --> 퇴실완료상태
        # 3가지로 분기
        # ------------------------------------------------------------

        # 오늘날짜의 출결정보가 없으면 출석(입실) -> INSERT
        if result is None:

            sql = """
            INSERT INTO attendance(id, attend_date, enter_time, leave_time)
            VALUES(%s, CURDATE(), CURTIME(), NULL)
            """

            cursor.execute(sql, (student_id,))
            conn.commit()

            print("입실 처리 완료")

        # SELECT절의 첫번째[0] 조회 열(leave_time)값이 NULL이면 -> 퇴실하지 않은 경우 -> 퇴실시간 NULL에서 수정 -> UPDATE
        # result값은 튜플로 (None,) , (18:00:00,) , (14:30:11,) , ...
        elif result[0] is None:

            sql = """
            UPDATE attendance
            SET leave_time=CURTIME()
            WHERE id=%s
              AND attend_date=CURDATE()
              AND leave_time IS NULL
            """

            cursor.execute(sql, (student_id,))
            conn.commit()

            if cursor.rowcount == 1:
                print("퇴실 처리 완료")
            else:
                print("퇴실 처리 실패")

        # 오늘 날짜의 학생정보도 있고, 퇴실시간도 NULL이 아니면 ->  퇴실한 경우
        else:
            print("이미 퇴실 처리된 학생입니다.")

except Exception as e:
    print("프로그램 오류 :", e)

finally:
    cursor.close()
    conn.close()
    print("프로그램 종료")