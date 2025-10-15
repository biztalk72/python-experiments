import random
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

class TicTacToe:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Ultimate Tic Tac Toe")
        
        # 스타일 설정
        style = ttk.Style()
        style.configure('ActiveBoard.TFrame', borderwidth=5, relief='solid')
        style.configure('TFrame', borderwidth=2, relief='solid')
        
        # 게임 상태 변수
        self.current_player = ''
        self.small_boards = [[[''] * 9 for _ in range(3)] for _ in range(3)]  # 9개의 작은 보드
        self.big_board = [''] * 9  # 큰 보드
        self.game_active = False
        self.active_board = None  # 현재 플레이 가능한 보드
        self.board_winners = [''] * 9  # 각 작은 보드의 승자
        
        # 시작 버튼
        self.start_button = tk.Button(self.window, text="게임 시작", command=self.start_game)
        self.start_button.grid(row=0, column=1)
        
        # 플레이어 표시 라벨
        self.player_label = tk.Label(self.window, text="")
        self.player_label.grid(row=1, column=1)
        
        # 게임 보드 프레임
        self.board_frame = ttk.Frame(self.window)
        self.board_frame.grid(row=2, column=0, columnspan=3, padx=10, pady=10)

        # 9개의 작은 보드와 버튼 생성
        self.buttons = []
        self.board_frames = []

        for big_i in range(3):
            for big_j in range(3):
                # 작은 보드를 위한 프레임
                small_frame = ttk.Frame(self.board_frame, padding=5)
                small_frame.grid(row=big_i, column=big_j, padx=2, pady=2)
                self.board_frames.append(small_frame)
                
                # 작은 보드의 버튼들
                board_buttons = []
                for small_i in range(3):
                    for small_j in range(3):
                        button = tk.Button(small_frame, text="", width=3, height=1,
                                        command=lambda bi=big_i, bj=big_j, si=small_i, sj=small_j: 
                                        self.button_click(bi, bj, si, sj))
                        button.grid(row=small_i, column=small_j, padx=1, pady=1)
                        board_buttons.append(button)
                self.buttons.append(board_buttons)
                
        self.window.mainloop()
    
    def start_game(self):
        """게임 시작 및 초기화"""
        self.game_active = True
        self.small_boards = [[[''] * 9 for _ in range(3)] for _ in range(3)]
        self.big_board = [''] * 9
        self.current_player = random.choice(['X', 'O'])
        self.active_board = None
        self.board_winners = [''] * 9
        
        # 버튼 초기화
        for board in self.buttons:
            for button in board:
                button.config(text="", state="normal", bg="white")
        
        # 보드 프레임 초기화
        for frame in self.board_frames:
            frame.config(style='TFrame')
            
        # 플레이어 표시 업데이트    
        self.player_label.config(text=f"현재 플레이어: {self.current_player}")
        
    def button_click(self, big_row, big_col, small_row, small_col):
        """버튼 클릭 처리"""
        if not self.game_active:
            return
            
        big_index = big_row * 3 + big_col
        small_index = small_row * 3 + small_col
        
        # 활성 보드 체크
        if self.active_board is not None and self.active_board != big_index:
            if not (self.board_winners[self.active_board] or self.is_board_full(self.active_board)):
                return
        
        # 이미 승자가 결정된 보드는 선택 불가
        if self.board_winners[big_index]:
            return
            
        # 버튼이 비어있는지 확인
        if self.small_boards[big_index][small_index] == "":
            # 수를 놓음
            self.small_boards[big_index][small_index] = self.current_player
            self.buttons[big_index][small_index].config(text=self.current_player)
            
            # 작은 보드 승자 체크
            if self.check_small_winner(big_index):
                self.board_winners[big_index] = self.current_player
                self.big_board[big_index] = self.current_player
                self.highlight_winner_board(big_index)
                
                # 큰 보드 승자 체크
                if self.check_big_winner():
                    messagebox.showinfo("게임 종료", f"플레이어 {self.current_player} 최종 승리!")
                    self.ask_replay()
                    return
            
            # 다음 턴을 위한 활성 보드 설정
            self.active_board = small_index
            self.update_board_highlights()
            
            # 다음 보드가 이미 끝난 경우 모든 보드 활성화
            if self.board_winners[small_index] or self.is_board_full(small_index):
                self.active_board = None
            
            # 플레이어 변경
            self.current_player = 'O' if self.current_player == 'X' else 'X'
            self.player_label.config(text=f"현재 플레이어: {self.current_player}")
            
            # 무승부 체크
            if self.check_full_game():
                messagebox.showinfo("게임 종료", "무승부!")
                self.ask_replay()
            
            if self.check_winner():
                messagebox.showinfo("게임 종료", f"플레이어 {self.current_player} 승리!")
                self.ask_replay()
            elif "" not in self.board:
                messagebox.showinfo("게임 종료", "무승부!")
                self.ask_replay()
            else:
                self.current_player = 'O' if self.current_player == 'X' else 'X'
                self.player_label.config(text=f"현재 플레이어: {self.current_player}")
    
    def check_small_winner(self, board_index):
        """작은 보드의 승리 조건 체크"""
        win_patterns = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # 가로
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # 세로
            [0, 4, 8], [2, 4, 6]              # 대각선
        ]
        
        board = self.small_boards[board_index]
        for pattern in win_patterns:
            if (board[pattern[0]] == board[pattern[1]] == 
                board[pattern[2]] == self.current_player):
                return True
        return False
        
    def check_big_winner(self):
        """큰 보드의 승리 조건 체크"""
        win_patterns = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # 가로
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # 세로
            [0, 4, 8], [2, 4, 6]              # 대각선
        ]
        
        for pattern in win_patterns:
            if (self.big_board[pattern[0]] == self.big_board[pattern[1]] == 
                self.big_board[pattern[2]] == self.current_player):
                return True
        return False
        
    def is_board_full(self, board_index):
        """작은 보드가 가득 찼는지 확인"""
        return '' not in self.small_boards[board_index]
        
    def check_full_game(self):
        """전체 게임이 무승부인지 확인"""
        return all(winner or self.is_board_full(i) for i, winner in enumerate(self.board_winners))
        
    def highlight_winner_board(self, board_index):
        """승리한 보드 하이라이트"""
        for button in self.buttons[board_index]:
            button.config(bg="lightgreen" if self.current_player == 'X' else "lightblue")
            
    def update_board_highlights(self):
        """활성 보드 하이라이트 업데이트"""
        for i, frame in enumerate(self.board_frames):
            if self.active_board is None or (self.active_board == i and not self.board_winners[i]):
                frame.config(style='ActiveBoard.TFrame')
            else:
                frame.config(style='TFrame')
    
    def ask_replay(self):
        """재시작 여부 확인"""
        self.game_active = False
        answer = messagebox.askyesno("게임 종료", "다시 하시겠습니까?")
        if answer:
            self.start_game()
        else:
            self.window.quit()

if __name__ == "__main__":
    game = TicTacToe()
