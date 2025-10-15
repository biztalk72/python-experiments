import tkinter as tk
from tkinter import messagebox
import random

class UltimateTicTacToe:
    """Ultimate Tic Tac Toe 게임 클래스
    
    이 클래스는 9개의 작은 틱택토 보드로 구성된 Ultimate Tic Tac Toe 게임을 구현합니다.
    각 작은 보드는 일반적인 틱택토 규칙을 따르며, 이전 플레이어의 수에 따라 
    다음 플레이어가 플레이할 수 있는 보드가 결정됩니다.
    
    Attributes:
        window (tk.Tk): 메인 게임 윈도우
        current_player (str): 현재 플레이어 ('X' 또는 'O')
        game_active (bool): 게임 진행 상태
        next_board (int): 다음에 플레이할 수 있는 보드의 인덱스 (None이면 아무 보드나 가능)
        main_board (list): 큰 보드의 승자 상태를 저장하는 리스트
        sub_boards (list): 9개의 작은 보드 상태를 저장하는 2차원 리스트
        buttons (list): UI 버튼들을 저장하는 2차원 리스트
    """
    
    def __init__(self):
        """게임 클래스 초기화
        
        게임 윈도우를 생성하고 초기 상태 변수들을 설정합니다.
        UI 요소들을 초기화하고 게임 화면을 구성합니다.
        """
        self.window = tk.Tk()
        self.window.title("Ultimate Tic Tac Toe")
        
        # 게임 상태 변수 초기화
        self.current_player = ''  # 현재 플레이어
        self.game_active = False  # 게임 진행 상태
        self.next_board = None    # 다음 플레이 가능 보드
        
        # 보드 상태 초기화
        self.main_board = [''] * 9  # 메인 보드 (9칸)
        self.sub_boards = [[''] * 9 for _ in range(9)]  # 서브 보드 (9x9)
        
        # UI 구성 호출
        self.setup_ui()
        
        self.window.mainloop()
    
    def setup_ui(self):
        """UI 요소 설정
        
        게임의 그래픽 인터페이스를 구성합니다:
        - 시작 버튼
        - 현재 플레이어 표시 라벨
        - 9x9 게임 보드 버튼
        - 서브 보드를 구분하는 프레임
        """
        # 시작 버튼 생성
        self.start_button = tk.Button(self.window, text="게임 시작", 
                                    command=self.start_game)
        self.start_button.grid(row=0, column=3, columnspan=3)
        
        # 플레이어 표시 라벨
        self.player_label = tk.Label(self.window, text="")
        self.player_label.grid(row=1, column=3, columnspan=3)
        
        # 9x9 게임 보드 생성
        self.buttons = [[[] for _ in range(9)] for _ in range(9)]
        for i in range(9):
            for j in range(9):
                main_row, main_col = i // 3, j // 3  # 메인 보드 위치
                sub_row, sub_col = i % 3, j % 3      # 서브 보드 위치
                
                # 서브 보드 구분을 위한 프레임 생성
                if not self.buttons[main_row][main_col]:
                    frame = tk.Frame(self.window, borderwidth=2, relief="solid")
                    frame.grid(row=main_row+2, column=main_col)
                
                # 게임 버튼 생성
                button = tk.Button(frame, text="", width=3, height=1,
                                 command=lambda r=i, c=j: self.button_click(r, c))
                button.grid(row=sub_row, column=sub_col)
                self.buttons[i][j] = button
    
    def start_game(self):
        """게임 시작
        
        새 게임을 시작하기 위한 모든 상태를 초기화합니다:
        - 게임 상태 활성화
        - 보드 초기화
        - 랜덤 선수 결정
        - UI 리셋
        """
        self.game_active = True
        self.main_board = [''] * 9
        self.sub_boards = [[''] * 9 for _ in range(9)]
        self.current_player = random.choice(['X', 'O'])
        self.next_board = None
        
        # 모든 버튼 초기화
        for i in range(9):
            for j in range(9):
                self.buttons[i][j].config(text="", state="normal", bg="white")
        
        # 플레이 가능한 보드 업데이트
        self.update_available_boards()
        self.player_label.config(text=f"현재 플레이어: {self.current_player}")
    
    def button_click(self, row, col):
        """버튼 클릭 이벤트 처리
        
        Args:
            row (int): 클릭된 버튼의 행 인덱스
            col (int): 클릭된 버튼의 열 인덱스
            
        플레이어의 수를 처리하고 게임 상태를 업데이트합니다:
        - 유효한 수인지 확인
        - 보드 상태 업데이트
        - 승리 조건 체크
        - 다음 플레이어 설정
        """
        if not self.game_active:
            return
            
        # 보드 인덱스 계산
        main_row, main_col = row // 3, col // 3
        sub_row, sub_col = row % 3, col % 3
        main_index = main_row * 3 + main_col
        sub_index = sub_row * 3 + sub_col
        
        # 유효한 보드 확인
        if self.next_board is not None and main_index != self.next_board:
            return
        
        # 이미 채워진 칸 확인
        if self.sub_boards[main_index][sub_index] != "":
            return
        
        # 이동 실행
        self.sub_boards[main_index][sub_index] = self.current_player
        self.buttons[row][col].config(text=self.current_player)
        
        # 서브 보드 승리 체크
        if self.check_winner(self.sub_boards[main_index]):
            self.main_board[main_index] = self.current_player
            self.mark_sub_board_complete(main_index)
            
            # 메인 보드 승리 체크
            if self.check_winner(self.main_board):
                messagebox.showinfo("게임 종료", f"플레이어 {self.current_player} 승리!")
                self.ask_replay()
                return
        
        # 다음 플레이어 설정
        self.current_player = 'O' if self.current_player == 'X' else 'X'
        
        # 다음 보드 설정
        self.next_board = sub_index if self.main_board[sub_index] == '' else None
        
        self.update_available_boards()
        self.player_label.config(text=f"현재 플레이어: {self.current_player}")
        
        # 무승부 체크
        if self.check_draw():
            messagebox.showinfo("게임 종료", "무승부!")
            self.ask_replay()
    
    def check_winner(self, board):
        """승리 조건 체크"""
        win_patterns = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # 가로
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # 세로
            [0, 4, 8], [2, 4, 6]              # 대각선
        ]
        
        return any(board[p[0]] == board[p[1]] == board[p[2]] != '' 
                  for p in win_patterns)
    
    def check_draw(self):
        """무승부 체크"""
        return all(cell != '' for board in self.sub_boards 
                  for cell in board) or all(b != '' for b in self.main_board)
    
    def mark_sub_board_complete(self, index):
        """서브 보드 완료 표시"""
        row_start = (index // 3) * 3
        col_start = (index % 3) * 3
        color = "light blue" if self.current_player == 'X' else "light pink"
        
        for i in range(3):
            for j in range(3):
                self.buttons[row_start + i][col_start + j].config(bg=color)
    
    def update_available_boards(self):
        """플레이 가능한 보드 하이라이트"""
        for i in range(9):
            for j in range(9):
                main_index = (i // 3) * 3 + (j // 3)
                if self.main_board[main_index] == '':
                    if self.next_board is None or main_index == self.next_board:
                        self.buttons[i][j].config(state="normal")
                    else:
                        self.buttons[i][j].config(state="disabled")
    
    def ask_replay(self):
        """재시작 여부 확인"""
        self.game_active = False
        answer = messagebox.askyesno("게임 종료", "다시 하시겠습니까?")
        if answer:
            self.start_game()
        else:
            self.window.quit()

if __name__ == "__main__":
    game = UltimateTicTacToe() 