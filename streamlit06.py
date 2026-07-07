import streamlit as st
import requests
import os

# 일부 서버는 User-Agent가 없으면 요청을 차단하므로
# 일반 웹 브라우저(Chrome)처럼 보이도록 HTTP 헤더를 설정한다.
headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/137.0 Safari/537.36"
    )
}

# Streamlit 앱 제목
st.title("파일 다운로드 예제")


def download_file(url, filename):
    """지정한 URL의 파일을 다운로드하고 진행률을 표시한다."""

    # 진행률 표시줄 생성(0%)
    progress_bar = st.progress(0)

    # 다운로드 상태 메시지를 표시할 빈 영역 생성
    status = st.empty()

    # HTTP GET 요청을 스트리밍 방식으로 전송
    # stream=True를 사용하면 파일 전체를 메모리에 올리지 않고
    # 일정 크기(chunk)씩 받아 저장할 수 있다.
    # 추가로, 서버 응답이 없을 때 무한정 기다리지 않도록 설정한다.
    response = requests.get(
        url, headers=headers,
        stream=True, timeout=30
    )

    # HTTP 오류(404, 500 등)가 발생하면 예외를 발생시킨다.
    response.raise_for_status()

    # 파일 전체 크기(Byte)
    # Content-Length 헤더가 없는 경우 0을 반환한다.
    total_size = int(response.headers.get("content-length", 0))

    # 현재까지 다운로드한 크기(Byte)
    downloaded = 0

    # 바이너리(Binary) 모드로 파일 저장
    with open(filename, "wb") as f:

        # 8192Byte(8KB)씩 데이터를 읽는다.
        for chunk in response.iter_content(chunk_size=8192):

            # 빈 데이터가 아닌 경우만 처리
            if chunk:

                # 파일에 저장
                f.write(chunk)

                # 다운로드한 크기 누적
                downloaded += len(chunk)

                # 전체 크기를 알고 있을 경우 진행률 계산
                if total_size > 0:

                    percent = int(downloaded * 100 / total_size)

                    # 진행률 표시줄 업데이트
                    progress_bar.progress(percent)

                    # 진행 상태 텍스트 업데이트
                    status.text(f"다운로드 중... {percent}%")

    # 다운로드 완료 표시
    progress_bar.progress(100)
    status.success("다운로드 완료!")


# 다운로드할 URL 입력
url = st.text_input(
    "다운로드 URL",
    "https://ash-speed.hetzner.com/100MB.bin"
)

# 저장할 파일명 입력
filename = st.text_input(
    "저장 파일명",
    "100MB.bin"
)

# 다운로드 버튼
if st.button("다운로드"):
    try:
        download_file(url, filename)

        size_mb = os.path.getsize(filename) / (1024 * 1024)
        st.success(f"다운로드 완료! ({size_mb:.2f} MB)")
    # 다운로드 중 발생한 예외를 화면에 출력
    except Exception as e:
        st.error(f"다운로드 실패: {e}")