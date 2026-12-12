"""TrafficWise DSS — redesigned dashboard UI. Core AHP/TOPSIS calculations are unchanged."""
import pandas as pd
import streamlit as st
import base64

import dss_content as C
import dss_core as core
import dss_state as state
import dss_ui as ui
import dss_charts as charts
import tab_input
import tab_problem
import tab_results
import tab_techniques

st.set_page_config(
    page_title="TrafficWise | Smart Traffic DSS",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded",
)
ui.inject_css()

# TrafficWise brand asset (embedded so deployment requires replacing this file only).
_LOGO_B64 = "/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAYEBAUEBAYFBQUGBgYHCQ4JCQgICRINDQoOFRIWFhUSFBQXGiEcFxgfGRQUHScdHyIjJSUlFhwpLCgkKyEkJST/2wBDAQYGBgkICREJCREkGBQYJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCQkJCT/wAARCAEYAaQDASIAAhEBAxEB/8QAHQABAQACAwEBAQAAAAAAAAAAAAEGBwMFCAQCCf/EAFQQAAEDAwEEBQYGCw0HBQAAAAEAAgMEBREGBxIhMRNBUWFxCBQiMoGRQpKhs8HRFRYjUlNicnSClLEYJDM0N0NVY3OEstLhJSc2RnWi8Bc1RZPC/8QAGQEBAAMBAQAAAAAAAAAAAAAAAAECAwQF/8QAKhEBAAICAgEDAwMFAQAAAAAAAAECAxESITEEIkETMlFhcZEzgaGx8OH/2gAMAwEAAhEDEQA/APT6IiwaiqKIKiIgiIqgIoqgKKogKKogiqIgKIqgIoqgiKogIiIIiKoIiqiAqiICIiCIqiAoiIKphFUDCIiCKqKoCIiCKoiCKoiAiiqAoqiCIhRARFUBERAREQFFUQRFVEFRRVAREQRFUQERRAVREBEUQEVRAREQRVEQEREBERAREQFFVEAKoiAoiqAiIgIiiCoiICIiAoqiCKoiCIiIKEUCqAiIgKKqICqIgIiICIEQEREBERAREQEUVQEREBEUQVFEQVERAREQEREBERAUVRBFVMKoCiqICFEQREVQRFUQFFUQRVEQRVFEBEKICIqgKKogIiICIiAiIgIiICKIgqiIgqKKoCKIgqiqICIiCKqLgqq+noy1sjyZHerEwFz3eDRxRMRvqHOrz5LrHTXerz0FPDQs6n1B6R/xW8B7SuN1imqONXd6+XtbE4RN9wUbWisfMu2JDfWIHjwQOa7k5p8Cul+1C1E5eyoeTzLp3FccmirVJ6pqY/yZT9Kbn8LRWn5/x/67/GOaLGnaWrqTjbb1Ux45MlJI+T6lxvu2obMB9kKNlZCOcsX1j6Qo5a8wn6UT9ton/DKVF1lr1Hb7sRHDIWTYz0UnBx8Oo+xdorRO/DO1ZrOpRdRJrDTUMhjk1FZ2PBwWurYgQfjLXnlJ6gr7Poimo6GZ8AuVX0E72Ow4xhhcW57CQM93DrWmtMbNKG42aGtr55hJUs32NhDQI2nlnIOT1rbhStOd50rjpky5Pp4o3p64orhR3OHp6Grp6uHOOkgkbI3PZkEhc68o7Iqq46K2u0tkiqC6nq5jSVDBwbMwsLmux98OB94616uBUZMcV1qdxKlLTO4tGpjpURRZLqiIgKKqIKiiIKiKIKiiIKoiqCFERAVUCqAiiqAiIgKKogiqIgIiICiqIIqiICKKoCiK5QEUTKCp4qI4BwwcEIOB7paj0YXdFH1y49I/kj6T7Av1T0sNKCImYLvWeTlzvEniVyqonaKoiIRVEQFEVQdJdNLUle81FOTR1QO8JYxgE94+kLntNxqHvdQ3CPo6yIZ3vgzN+/b9PYu0X4fEx7mPc0FzDvNd1tPco1qdw0m8zGrdtK+VQ0nS1jIOALg7P/1OWsdE3fV0thdBatNzXWmpssjqGggM/F/Hx2DitneVQM6XsZJwBcHfNOXHsy1vpn7RrdTSXGhoJaCARTwzytjc1wzl3HmHc8jtV/V5bY/TVmtOXf8A3hl6WZjPOr8ev+8tU7Mayqr9sViqq4k1UlwzJlu7g7jhjHVjGMdy9jDkF5Q09eKC/eUJb7lbGgUk9yBY4DHSYiIL8fjEE+1erxyW2eZmKzMa68fhlh827335VRVTC52yoiIIiqiCqKqIKiiICIiAqoiAUREBVREBVREFREQFFUQEREEVREBERATn4lRY1tHvtRp7RtxqqGN01wmYKSiiZ60lRKdxgHfl2fYrVjc6RM6jbzhr3avqy8a7ucWnr7doKPzk01HTUUrgHhno5DW8y4gn2rK9PaB233uJk1bq24WWFwzirrnulx+QzOPaQtjbJdkVu2e26OqqY46m/wArPu9UfS6HPOOM9Q7Tzce7AWw+S6b54j20hz0wzPdpagZsi2hbg3trd0DuvEchH+NdFrjRO0LRela+/nahda1tE1r3w5fGXNLg04O8eIyOpb9WC7cf5KNR/m7PnWKuPNabRE/6WvirFZmHl3/1Q1zn/i+9/rblsPZXR7QNpkFxqW7RbvboqJ7I+Mj5S9zgTy3hgABaVI4r0Z5KY/2PqL86g+bcuvN7aTMQ5cXutES7g7ItoOMja5dSeoGOTHzix3UGzzbVaoXz27WdZeI2jPRwVr45SO5r+B9jl6BUXFGe0edfw7Jw1l5J0btT1jYdc26LUN7vElNHVNgraStld6LXeid5ruRGQ72L1ueC1/ta2U0G0SzySQxxwXyBh82qhwMn9U89bT1H4J4jrC7jZneqm/aHtVVXRSxVsUXmtUyVpa4TREsdnPaW59qtmtW9YtHSuOJpM1llCiE4bvHgB1nkujumutK2UkXHUdppnD4D6pm97gSVzxEz4bTMR5d6iwKq267O6XgdRxSn+pglf+xq+I+URs7Dt1t2qnH8WikP0K/0r/hX6tPy2Ui19Ft40BK4D7L1LCet9DOB/hXaUe1nQtc8Mi1TbGvPwZpDEf8AvAUTjtHwRkrPyyxF89HcaK4s36Krpqpn30ErZB8hK+lVX20l5VAzpex9n2Qd805a/wBJ7PbFV6epaytgdVT1UYlLjIQGA8g3B+XtW9Nr2z5+0TSvmNNMyKvpZhU0pkOGOcAQWOPUCCePUcLz++0bTNCfY+xzUIhNwnNPQxPMUu/J1hjg7hzzx4cV10mbY4rSdS8/1NLctw4tBWhtk232agieXxwXABrnHjumNxGe/ivXo5DwWgNkWxnUdv1fHqzV0baU0znzRQvlbJLLK4Eb7t0kNABJ55Jxwwt42m7013jmfTElsUhj49Y6j4FZ+pvEzEb26fTY7RSZmH3oii524iqiAiIgZVKiqCIiICIiAiIgImUQAiIgKqKoCKIgKqIgqiqICIiAoqogL466001wq6CqqA5zqCV00LM+j0haWhxHWQHOx2ZyvtRTE6JjaKoigRYPtw/kp1H+bs+dYs5WC7cf5KNR/m7PnWLTF98KZPtl42K9GeSkf9j6j/OoPm3LziTxXpjyXLVXUWnLxWVNJPDBW1MTqeR7CBM1rCCW9oycZXoep/py4sH3w3YjnNY0uc4Na0ZJJwAO0rW20HbtpzRRloqVwvF1Zlppqd4DInf1knEDwGT4Lzvq/abq7aLVCnq6qboJHYit1E1wjJ6hujJefHK48fp7W7nqHVfPWvUdy9F6t29aM0s99PFVvu9YzI6KgAe0HsdIfRHsJWotR+Uvq27F0dop6OzQng14b08uPyneiPY1a603TWEXKRmqqi50dLC0kx0dOHTSPH836RG54kH2Lk1BeLXdZYaWw6ehtdLGd2Noe6epnceuR59Y9jWgAd666YKV+Nua2a9vnTIay1601LTRXPVup22+3zDfjmu1wx0je2OBhLnexoXSVcWi7bG+KKpvN4qiMMmijjo4A7qOHb73e5uVnGhfJz1BqHcrL+82OhcN4RlgdVSD8jkz9Lj3LfOktlWkdFtY+2WmJ9W0Y88qfus5/SPq/ogKL56063v9k0w2t2816J2b68uLzVWzTNO6KVo3am70zOjaO1gl/aGlbUtWxDWc7QbrrptuaecFppWsA7gQGD5Ft+9Nu7qJxsstAysHFormPdG7uJYQR48fBaBvflG6309dKq1XLTVlpqylkMcsbjKcHtB3uIIwQesELKMmTJ9ul5pTH922waTYPZYyH1+odU3CTrL7i6MH2NH0r7G7CdB8TPa6qqcebqivneT/ANy1rYPKiuU14o4b3aLZBb5JGsnmp3SB8TScb4ySDjmR2ZXohr2yND2ODmkZDmnII7Qssk5afdLSkY7eIYHBsL0DSSdLSWeell5iSCunjcPaHrv7dpSS0EeZahvnRjlDV1AqmeGZGl3ucu/RZTktPmWsUrHiH5YHBoDiHO6yBjPsWr9rYA1ts1JGSb0f2MW0lpLbdrSyWrWWijJWxTPtFxdVVsEB35YmYbjIHwjg4HNXwRu/8qZp1VuwcFiVsabNq+oowd2Cqbljerj6Tf8A9BfVpLW0OrzK6msl+oIWMD2zXGj6FkuTjDTk5PX4Lh1iPNa+2XFvBzJNwnwIP1rDJWa+fh1+nmLTNfzDKVVOHs6lVLEREQREwiAiIgIiqCIiIKoiICJhEBVRVARFEFRFEBVEQERRBUREBEUQEVRAURVAWEba4JanZdf4IY5JJZIY2MYxpc5xMrMAAcSVm6xzXWvLNs/s5uN2n9N2W09MzBlqHj4LR+0ngFfHvlGlb64ztpvRGxOzaQtQ1btJnp4mQYkbQSuzHEerpMeu/sjGR255DG9pW3+66m6S16b6az2bHRl7fRqKhvLBI/g24+C3j2nqWG6+2i3vaFdPO7pL0dPGT5vRxE9FA3uHW7tceJ7hwXZbONmE2shNeLrVC1aZoMurK+Q7u8BzZGTzd2nkM9ZwF6PDXvyeXDy37aMX07ZW3+801ufcaC2Mmdh1VWybkUY6yT1nsHWexbBuGt9PbNoJbTs7ibV3JzTHU6kqWB0ju0QNPBre/l+VzWFa1rNN1t+mfpS2TW+1sAZG2aVz3S4+GQ71c/e5P0D7NnOz257Rb6230YMVLHh9XVubltOz6XHkG9fgCr21McreFK73qPLh0tpTUW0q/wAkFA2WsqpXdLVVc7yWx5PF8jzn6SeoLfdLYdCeT5aYrnc3G536ZruikLAZpSOYiaeEbRkZcePHiTyWzNJ6RtGirPFabLTCCBnFzjxfM/re93wnH/QYCxfbboM640bN5tFv3O3ZqqTHN+B6cf6TeXeAuSc/O0VnqHTGHhXl8tCao276t1Deaatp6k22lpJ2zwUVO4hhLTkdI7nJnkc8OPJeptJ6lo9X6dob5Qn7jVxB+5nJjdycw97XAj2LwkDvcuS3b5NWvBabxNpOtmxTXFxlpN48GVAHFv6bR729619RhjhuseGeHLPL3fL0utD+UzoRtRRU+saKL7rTbtNXbo9aMn0Hn8kndPc4di3vzWI7WNQ27TWgLxV3GKKojlgdTMp5OU0kgLWt8OZPc0rjw2mt406stYms7eK8Z6vevVXk767OpdKmx1ku9cLOGxtyeMlOeDHfo+qfBvavMd3s1fYqvzK500lNUCOOXcfzLXtDmn2g/tHUu22fawqNC6ror3CHPjiduVEQ/nYXcHt8ccR3gL0c2PnXUOHFfhZ7fRcNHWU9wpIKyklbNTzxtlikaeD2uGQR7CuZeU9LbXu2rXtRojSoZa3H7M3KTzWjDRlzfvngdZAIA/GcF8OybY5Q6SpIrze4GVuoqgdLI+b0xSk8S1ueb/vn8yeXDn1GmGs2q7Xq7U8g6Wx6Y/eluPwZZ8n0+/jl3xFuZb3maV4R/djWOduc/wBlye0nxWOa6YDZmPPwJm/KCsjWO64ObRHGBkyVDAB28CuW/iXZg/qQ72BxdBE49bGn5FyKMZuMaz70Ae5fpWZSgVUVRCIiIKoiIKiIgIoqgiKqICIiAgREFRTKqAiIgIiICKIgqIiAiIgIiiCqIsZ2g6/tezyxPuVwd0k78spaVrsPqJMch2Acy7qHfgKa1mZ1CJmIjcuLaLtHtOzmzee1x6army2ko2uw+d4/Y0dburxwF4/1bqy7a1vU13vFSZp5ODWDgyFnUxg6mj5eZyVNV6ruus73Pd7zP0tRLwAbwZEwcmMHU0f6niVy6K0fcNc6iprJbQA+U70srh6MEQ9Z7u4dnWSB1r08WKMcbny4MmSck6h1FG6mZWQProppqVsjTLHC8Me9meLQ4g4JHXhZvtD2ou1ZR0Vjstv+wmnKFjRFQMcDvvHwnkcDjqHiTxPDtttf2p6efQ6N01aaMVFsaBW3LdBne/H8GXDmeO84nkSAMYK1aOPBaV1fVphSd13V2Gn7BX6ovdJZ7ZF0tXVyCNg6m9rndjQMknsC9p6F0VbtBadp7Nb27276c85GHVEpHpPP0DqAAWsvJo0I222SbVtZEPOrjmKkyOLKcHi4fluHuaO1buXF6nLueMeHX6fHqOUoqoquR0PI+3nQY0brB1VRw7lsu29Uw7o9GOTP3SP3neHc7uWuaSqloaqGqp5HRTwPbLHI08WOacgjwIXtHajoiPXuj6u1ANFYwdPRyH4MzQcDwcMtPj3LxVLFJDI+KWN0cjHFj2OGHNcDgg94K9T0+TnXvzDz81ONuntvZ1rSDXukqK9R7rZ3t6Oqib/NTt4PHh1juIWA6mDNqe16i0wB0tk0x++7hj1ZJ+GGHt6m/HWn9lO1SfZubuxzHTU1XSufFGOTKpo+5uPceTu7HYvQexLSE2mdINrrkC68Xp/n9bI71yXcWNPeAcnvcVzXp9KZt/Del/qRFf5Yz5SOg/szYo9U0jM1VrbuVIaOL6cnn+g458HO7F5m6179qIIqqCSnnjbJDKwskY4ZD2kYIPcQV4p2laLl0Fq+ss5DzSg9NSSH4cLvV49o4tPe1a+lybjjLP1OPU8obp8mnXgrrXNpCumzUUIM9FvHi6En0mD8lxz4O7lmW2vWMulNGyQUJcbrdneY0bWesHO4OcPAHA73NXk/TOoqzSl/ob3QHFRRyiQA8njk5h7nAke1egNK1jNsu1n7Z42St0/puFjaNkgxv1DhnJHaDk/oMUZcURfn8Jx5JmnD5bI2b6Oi0Jo+gsrWt6djOkqnt+HM7i8+zkO5oWTqKrhtMzO5dcRERqBdBf2isvFooRxHSOnf3Nb/AOFd+ultjfP71XXM8Y4/3pAe0N9Yj28FW34bY51u34d1+1ERSyERRBVERAVUVQFFVEFRRVARFCgImUQAiIgKhRVAREQEREBRVEBERAyiiqAiIg6HWms7XoSxTXe6yEMZ6MULP4SeQ8mNHb8gGSV441vrO6a8v014uknpO9CGFpO5Tx9TGjs7TzJ4levNW7NdNa4qoKm/UlRVSQMLIgKqRjGAnJw1pAyes8zgLov3Puzr+hJv12b/ADLrwZMeONz5c+XHe89eHkHuwt0aJ15pPZns2rJbNWtrdYXBgL2ugeOhceDW7xGC2MEngfSctrfufdnX9CTfrs3+ZT9z7s6/oSf9dm/zLS/qMdo1O2dcF69w8izTSVEz5ppHySyOL3vecuc4nJJPWSVz2m2T3q60Vsp/4arnjp2dxe4Nz8q9afufdnX9CTfrs3+ZfXaNiOhbHdaS60Noljq6SUTQvNXK4NeORwXYPtVp9XT4Vj01mZW2309pt9Nb6RgZT0sTYI2jqa0AD9i+lRVefvbuiNCIigF5d8pDQpsepY9R0UOKK7E9NujhHUgcfjj0vEOXqFdBrzScGt9KV9jm3WunZmGRw/gpW8WO9h59xK2w5OFts8tOddPK2xjRA1vrelgqI96gosVdX2OY0+iw/lOwPDK9kBa82JbO5tAaWe25Qtju9fJ0tU0ODujA4MYHDgQBk+Lithq3qMnO3XiFcFONexav8oDQZ1ZpE3OkjzcbOHTsDRxlhx90Z7hvDvb3raKhAIwQCOwrKl5raLQ0vWLRqX8/o2ule1kbXSOcQGtaMlxPIDxXtXZfoxmhNGUNqc1oq3Dp6xw+FM7Bd7uDR3NWvdP7Cn2ra9Ld3U0bdOUrjXUeHA5lPqxbvPDHEnPLAat3ro9Tmi0RFWGDFNZmZERFyOl8d0qJYqcRU38ZnPRxfik83HuA4+5ctFSR0NLFTQj0I27ozzPee8nikcJ6Z1RJ/CEbrR943s8TzPs7FzotM9aEREVEREEREQFVFUBERBFVFUERVEEREQAqoqgIiiCooqgIiICIiAup1BquxaVjhlvl1pLcyclsRqH7u+QMnHhkLtlit/0NR6p1Zbbnd6eOporVTvNPBJ6THzvcMuc3rDWsGAeBLu5WrrfuVtM66SLaromYb0WpaCRva0uI94C/DNreg5H9GzVVre88mtkJJ9mFlE4EdHK2MBrRE4ANGAPRPUvJHk+5O1i05cciKp6/6ly3pjras2/DK97VtEfl6QftY0LE7dk1RbYz1B7y3PvCyS33Gku1DBX0FTHU0tQwSRTRnLXtPIgrivFlt2oaCW33WjhrKWUFro5W59x5g944hddobT0uk9NU1jkk6ZlE+WKCTOS6HpHGPPfukA94WM8ZjceWkct9u+VTB7DnwTHcqLiIATyBPghBHEggIC6+93+1aboHXC8V9PQUrSGmWZ+ASeQHWT3DiuwweoZXnPX17m1B5RFhs1S4PoLXXUsMcLuLd8gSPdjtJIHg0LXFj5yzyX4w3Jb9pmlLleI7NFdeiuMuDFT1UElO+XPLd6Roznq7VkNfX0lqo5a2vqYaWlhbvSTTPDWMHaSVj2qdnNk1feLTd7nHU+dWuQPidFJudIA4ODX8MkBwB4YPPtWn/KY1BUVGo7JpgSPZRBjKqePk2R75C0Z7cBpx+UVamOt7RFUWvakTMtss2taLfWU1K+9NgdVgGnkqKeWGKcE4yyR7Q0jvzhZTVVdPRRdLVVENPHkN35XhjcnkMlY9rjZ1ZNeWqntl2jqGRUsgfC+ncGOYMbpaCQfRI4Edw7FjG2HZRX7QbfZ6e0V9PTm3Fzegqt4xvaWtAdwBO8A3rHEEqsRSZiN6TM3iJ+Wze9VdVpWyyad03bLPLVurJKKmZA6dwwXloxnB5Ds7sLtQM96znz00jx2i+ae50NM8snrIInjm17wCvqwRzB9y6LWNvFXaXTtaDJTHfB693kR9PsVbTqNr44i1oiXa09dSVZIp6mKbHPcdnCtTXUtGAamoihB5F7sZWP6EqGuoKin4B0cm+R2hw/0Xd3ahbcbbPTOaCXsO7nqd1H3qIncbWvSK5OM+H6hudDUPEcNZTyPPJrHgkr6Vgug52x3OaF7Q100Xo9uWnJH/AJ2LOkrbcbTmx/TtxfK67W9rtx1bTh2cbpeM58F9HSM3g3fbvEZAzxI8F0tNTMrdUVdaW+jSMbA09smMk+IBwuCs01V1GpGXNlRGIQ5rjnO+3HUO7603JwpvUzrpkiKK4PYVZiIic0BExhRAVREERVEEREQEVUQVERBEREBXKiICqiICIiAqoqgKIiCqIqg4qv8Ais/9m/8AwleRfJ8/lZtP9lU/MuXrqq/is/8AZv8A8JXkfyfR/vYtP9lU/MuXXg/p3c2b76vXiwDbebjR6BuF3tl7uNrqKFrXgUku4JQXtaQ7hnkeYIWfrBduX8lOof7FnzrFhi++G2T7Zax2NW7UWvdG3S1m+V1toTXOkq6+N5fU1DnRsxE1zj6LRguceZy0DrWbbHdmup9n92vDbpeI6u1TBrKaJsrnb7g7PSlp9Q7vDHHOe4LrPJbydEXTJ/8Ak3fNMW45JGQxvkle2ONjS5znHAaBxJPcts2SYtNY8MsVImsWlo/Rxvu1HaHfW6vprpDZraHsgtpdJDTtf0m60Oxjfdugu4k58MLqdrrJtjepLNdtHVdTboKxkhnoOme+nkMZbwLHEjDg7B7MZGFmto2q3jaRf6q06IpKamt1GAZ7zcGmTAJIHRwgjJODjePIZIC155StmqLULA6qu1ddaiZlTvy1TmhrcdHwZGwBrBx6hk8Mk4WlNzeInr9FLa4TMfy9CNFLqnTkTpmzNprjSskLYpXRvDXtDsB7SCDx5gry/etN0MXlBRWOM1QozdKeMl1TIZd0saT90J388eechemtHDGkLH/06m+aavPN/wCPlPQ/9Ypfm2Knp51No/RbNHVZehbHpG16fiqY6E15FUAJPOK2ac8AR6Je47vM8sfIvM23WwUVg2g0Nut/nXQvpadx84qZJnZMjgcOeSRwHavWQ5LzB5Ro/wB6dv8AzOl+deo9NaZun1FYir0DYNEWjTNZJVW91xMr2GMiouE07cZB4Ne4gHhz5rU/lJ1t7sP2LqrdqK7U1PXulilo4qgsj9ENII3cHrOQSVvc8z4rQ/lV/wDt2msc/OKj/AxVwTM5I2nNERSdNn7P65kGzSw11bN0bI7VFNNLI4nAEeXOJ8Bla90feLlt01Dc6quqayg0lbXtjhoKaZ0JrHOyR0r24cfRGS0EDiB2k9tcen/c3fcQ50n2vR5Dee7uN3v+3K6LyV7lA+w322dI3ziKrZUbnXuOYGg+9hCtEara8edqzO5rWfDn2uaLk0NZabU2gxcbZWUlQ1lRFQyyPjfE7PpuYSQcEDPDGDxWy9F3G4al0XbK6+0fmlZWUwNRDuluCcjO6eIyMOx1ZWQZxxBIX5Dmvzhwdg4ODnBWNsnKupbVpxtuGB6akdaNRuo35w9zqd2e3Pon5PlWXXypdTW2QRuxNMRBFjnvuOB7uJ9ixXWlO6ju0NZES3pWhwI+/b/4F38FULxdKR8bMwU8AqXE/hHjDR7Bkrmr1ur0MscuOX9P9MWuFP8Aa1qGF0QIijLJGuPwm4w76Vn09VFT0slS4jomMMme0Yysd1zQiWihrACXQO3Dj713+v7VxUVaLtZLfbZHenLL0MgHPo2ekfk3Qpj2zMF4+pSt5/aXdaepX0lrjdKS6aoJqJD+M/j8gwsframrg1bBSvraiWEzRkMc7gAeOMDAWZDhwHAdiwq6f8c0+Bx6SH9gU36iFME8rWmfxLt9VXSehipoKeXoDUOIfLjixgxnHfxX0z6fpp6cCnmnimxllSyZxcT1E8cELkvdlivdMIpJHRyMO9G8ccHvHWFigfftJu3d3fpc9fpRn6Wn3KLTqe/BjjlWIpOpj/LLqOeSgs0c1ykd0kURdM488jOV1lmdUalbNW1pkZSb5ZDTscWjA5lxHElfm63Jl10jPVxNI3sB7ee6Q4ZC4tJ0VLcbOC8zNeyRzXBk72jnkcAewqd7mIIrqk2nqd6/Zx3iWo0rXU81HLK6jmzvwSvLmgjnjPLgVlUUrJo2SxneY9oc09oPFdbNpu21IaJ4ppQ3kHzvOPlXYwQsp4Y4YhuxsaGtGc4AU1iYZ5L1tEa8v2qoisxFVEQEREFyiiIKiKICIiAEQIgIiqCIiICIiAqoqgIiIOq1JdZLTaqiWG3V9wndG8RwUcJkc92OAPU3ieZK81bK9Hay0Zru13u46QvTqSLpI5jHBlzQ9hbvAZ44JBx2L1SmB2LbHl4RNdeWd8fKYnfh+YZRPE2RrXtDhkCRha4eIPELBttMVdcdA3Gz2u1XC5Vtc1kbGUsJcGgPa4uc7kODTw5lZ2nNZ1txna9q7jTUPk82y8aXstwtF7sVzt0s1X5xE+aA7j2ljQRvDgCC3r7VtC+2z7NWS4WzpTCKymlp+kHNm+0tz7Mr7sBFN78rckVpxrxeaNnMG0HY7fa+gOibjeKWr3GSGmaS15ZndfHIAW4w48Dj2YXa7bNJa81vabZepLGIzA6SP7FUbunnpo3gHfe4eu4luC1ow3hzySPQSYWv1/dy12z+j7eO+mIbOLneKnSdGLrp+rtAoqOKAMnO9NM5jQ0uEY4hvAYB9Ik8uHHTN3sOqKnbU3WMOj7++2sucM4/e+HujYGtLg0nuJAXpVMDsCrXLxmZiPKbYuUREz4cdPOKiBszWSta4ZDZIyxw8WniF5y20aa1RrDXsd0s2lr1PSU0EMPSGnLOkcxznEgHjjjjJXpFMDsUY8nCdwtfHzjUvnt9e25UjKltPVU2/wA4qmIxyMPYQf2jgtNeUVZb5q11moLHp+7XA0b5pJpooD0Y3g0AAnGTwJ4cFu5Q44k4UUvwtygvTlXjLEdnUEk+z62We7Wqro5aehZRVVNVwlu9hu6QDycCOztWkrjsy17si1Wb1ouCoulCN4RuiZ0ruiJ4xTRjieQ4jsB4FelIK6kqJDFBUwSvHNrHgkexc6tTNNZmY8Si2HcRE+Yaes+0Larq8MorfomCySO9GW5V4kEUI63NY8AuI6hxW0rFaWWO1wULJpahzAXSTynL55HEufI7vc4k/J1L7zxPFVVvffURpNaa7mduk1bbnV9pJijdJNC8PY1oyT1ED2H5FdKW6S32lvTscyeZxe8O5gcgPd+1dyiy4xvbf6k8OD57hSNrqGeldw6VhaD2HqPvwsc0XZ6ilmqKqshfG5o6Nge3B48XEe4BZWiTXc7TXLNazSPkKw2401bNqmOuioat0EckeXCI8QMZKzJEtG0Y8nCZl1N1lrKaso6ylpJqmNrXsmYzg7dOMcD18F+bjcRXW6emp6OskmmjLBG+nc0AnrJPAY8V3CZTRF4668Ops1jbRWQ0FUGvMocZdw8Mu6h4cFj0dJe9KVb3U0DqymfwO60uDx1ZA4tKzdOSiawtXPMTO+9sep7jfbuRFHQfY6F3r1DyS5o690EDiu/ijbDGyJgwxjQ0DsAX6KKYjSlrb8RowiqilQVURAREQETCICIiCFFUQFVEQVFFUERVRBUUVQRFcKIKiIgYRRVB+XPawZcQB3rifW0rPXqYW+LwFzJhSPlN2t4519KPGVv1rjN+tLedzoR4zt+tfdgJujsCdI7dd9slkHD7MW7P5yz61DqexN53u2Dxqo/rXY7rfvW+5QxsPNjPihT0dusOrdOjnf7SP75H9a/J1hpsf8wWj9cj+tdr0Uf4OP4oToY/wcfxQnR26k6z0y3nqKzj++R/Wg1ppg/8x2b9dj+tdr0EX4KP4oToIvwUfxQntO3xUGorLdZ/N7fd7fWTYLujgqGPdgczgHOF1+t55orS1sTnNEkoa8t7ME4PcSu/bGxpy1jGntDQFxV1HFX0ktLMDuStwccx3jvCraNxqGmK3G0TLC71Q2y22+kqrbV4qcg7zJMl3DicdXH6lm0cn73ZLKQ30A55PAN4ZKwywaXlbeZfO4vuNI4HJ5Su5tx3dazfnzVKflv6mY6rE7/X93TnWumB/wAx2b9dj+tT7dNMHj9sdm/XY/rXbdBF+Cj+IE6CL8FH8QLX2uP3OqGstMnlqKzn++R/Wr9uGm+X2w2j9cj+tdp0MQ/mo/ihXoYvwUfxQnSe3V/bdpw8tQWj9cj+tftuqLC/1b5az4Vcf1rsOhi/BR/FCoijHKNg/RCdHb4RqGzHld7ef7yz61yC9Wtwy25URHdO3619e4371vuVwOwKOjt8zblQv9WspneErfrXK2pgf6s0bvBwK5MBMIkRVRQCKogiKqICIiAiIgqYUVQEKiqCIiICIiCoiiAiIgIiICqiICJhEBFVMICqiBBUREBEUQFVFUBEUQVRFUERXCYQEREEREQE60RAREQECqICKIgIiIKoiICIiAiIgKqBXCCIqogIiICIiBzREQEREBERBURRBUREBERBCiIgIiIKoqiAiIgiYVRAREQEREBERARFEFRREBERBUUyiCqIiAiIgIiYQEREBVREFRRVAREQRERARFUBERARERCIqiJRFUQERRBUREEVREETKIgqKIgIqiAiIgiqIgIoqgIiIIiqICIiCIqogIiIL1KYVUQEREBERARFUERFUBERAUREBEOEQFURAREQEREEVREBMoiAiIgKIiAhREBERAREQVREQVERBFURBFURAREQFERAVREBREQEREFREQEREEREQFURBEREFREQRVEQRERB/9k="
_LOGO_HTML = (
    '<div class="brand-logo-wrap">'
    f'<img class="brand-logo" src="data:image/jpeg;base64,{_LOGO_B64}" alt="TrafficWise logo">'
    '</div>'
)
st.markdown("""<style>
/* Improve contrast for values, tables, numeric fields and chart labels. */
:root { --gdg-text-dark:#172b45; --gdg-text-medium:#263b55; --gdg-text-light:#42566f; }
.stApp, .stApp [data-testid="stMain"] { color:#172b45; }
.stApp input, .stApp textarea,
.stApp [data-testid="stNumberInput"] *, .stApp [data-testid="stTextInput"] * { color:#172b45 !important; }
/* Pairwise comparison selectbox: its closed control is charcoal, so its value must be white. */
.stApp [data-baseweb="select"] [role="combobox"],
.stApp [data-baseweb="select"] [role="combobox"] *,
.stApp [data-baseweb="select"] input,
.stApp [data-baseweb="select"] span { 
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
    opacity:1 !important;
}
/* Keep the opened dropdown menu readable with dark text on white. */
.stApp [data-baseweb="popover"] *,
.stApp ul[role="listbox"] *,
.stApp li[role="option"] * {
    color:#172b45 !important;
    -webkit-text-fill-color:#172b45 !important;
}
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricLabel"] { color:#172b45 !important; }
.stApp [data-testid="stDataFrame"] { --gdg-text-dark:#172b45; --gdg-text-medium:#263b55; --gdg-text-light:#42566f; }
.stApp [data-testid="stDataFrame"] [role="grid"] { color:#172b45 !important; }
.brand-logo-wrap { background:#fbf7f0; border-radius:12px; padding:5px; margin:0 auto; max-width:245px; overflow:hidden; }
.brand-logo { display:block; width:100%; height:auto; border-radius:8px; }

/* FINAL OVERRIDES: AHP pairwise selectboxes (closed control + opened menu).
   Streamlit uses BaseWeb; target the widget itself rather than generic spans. */
div[data-testid="stSelectbox"] > label,
div[data-testid="stSelectbox"] label,
div[data-testid="stSelectbox"] label * {
    color: #172b45 !important;
    -webkit-text-fill-color: #172b45 !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: #ffffff !important;
    background-color: #ffffff !important;
    border: 1px solid #c7d4e3 !important;
    color: #172b45 !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div * {
    color: #172b45 !important;
    -webkit-text-fill-color: #172b45 !important;
    opacity: 1 !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] input,
div[data-testid="stSelectbox"] div[data-baseweb="select"] span,
div[data-testid="stSelectbox"] div[data-baseweb="select"] div {
    color: #172b45 !important;
    -webkit-text-fill-color: #172b45 !important;
}
div[data-testid="stSelectbox"] div[data-baseweb="select"] svg {
    color: #405873 !important;
    fill: #405873 !important;
}
/* Dropdown menu is mounted in a portal, outside the selectbox widget. */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-baseweb="popover"] ul,
ul[role="listbox"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    color: #172b45 !important;
}
div[data-baseweb="popover"] [role="option"],
div[data-baseweb="popover"] [role="option"] *,
li[role="option"], li[role="option"] *,
ul[role="listbox"] * {
    background-color: #ffffff !important;
    color: #172b45 !important;
    -webkit-text-fill-color: #172b45 !important;
    opacity: 1 !important;
}
div[data-baseweb="popover"] [role="option"]:hover,
li[role="option"]:hover {
    background-color: #eaf2ff !important;
}
div[data-baseweb="popover"] [aria-selected="true"],
li[role="option"][aria-selected="true"] {
    background-color: #dceaff !important;
    color: #102b50 !important;
}
</style>""", unsafe_allow_html=True)
state.init_state()
inp = state.current_inputs()

# Sidebar navigation
with st.sidebar:
    st.markdown(
        '<div class="brand">' + _LOGO_HTML + '</div>',
        unsafe_allow_html=True,
    )
    page = st.radio(
        "NAVIGATION",
        ["Dashboard", "Problem & Alternatives", "Decision Matrix", "AHP & TOPSIS Analysis", "Results & Recommendation"],
        label_visibility="visible",
        key="main_navigation",
    )
    st.markdown('<div class="sidebar-foot">SMART DECISIONS.<br>SMARTER CITIES.</div>', unsafe_allow_html=True)
    st.divider()
    if inp["errors"]:
        st.error(f"{len(inp['errors'])} input issue(s) — calculations paused")
    else:
        st.success("Inputs validated")
        st.metric("Recommended option", inp["result"]["best"])
        st.metric("AHP consistency (CR)", f"{inp['result']['ahp']['CR']:.4f}")
    st.button("↺ Restore baseline", on_click=state.restore_baseline, key="restore_sidebar", use_container_width=True)

# Main header
st.markdown(
    f'<div class="top-header"><div><div class="eyebrow">TRAFFICWISE DSS · AHP + TOPSIS</div>'
    f'<h1>{C.PROJECT}</h1><p>Using multi-criteria decision analysis to select the best traffic congestion reduction strategy.</p></div>'
    '<div class="header-status"><span class="status-dot"></span> LIVE ANALYSIS</div></div>',
    unsafe_allow_html=True,
)


def metric_card(icon, value, label, accent="blue"):
    st.markdown(
        f'<div class="metric-card"><div class="metric-icon {accent}">{icon}</div>'
        f'<div><div class="metric-value">{value}</div><div class="metric-label">{label}</div></div></div>',
        unsafe_allow_html=True,
    )


def dashboard():
    if inp["errors"]:
        st.error("Resolve the invalid inputs before reviewing calculated results.")
        for error in inp["errors"]:
            st.write(f"• {error}")
        return
    res = inp["result"]
    ahp = res["ahp"]
    rec = core.build_recommendation(res, core.baseline_result())
    changed = core.changed_inputs(inp["A"], inp["X"])["modified"]

    cards = st.columns(4)
    with cards[0]: metric_card("🚗", "05", "ALTERNATIVES")
    with cards[1]: metric_card("⚖", "05", "EVALUATION CRITERIA", "violet")
    with cards[2]: metric_card("✓", "AHP + TOPSIS", "DECISION METHODS", "green")
    with cards[3]: metric_card("▥", "DYNAMIC", "ANALYSIS & RECOMMENDATION", "cyan")

    st.markdown('<div class="section-heading"><span>01</span> Decision inputs</div>', unsafe_allow_html=True)
    left, right = st.columns([1.12, 1])
    with left:
        st.markdown('<div class="panel-title">Decision Matrix Input</div>', unsafe_allow_html=True)
        perf = inp["perf_display"].copy()
        # perf_display already carries the formatted alternative labels ("A – name")
        # from dss_core.to_display(); its index is not the bare A-E key.
        perf.index = [str(label) for label in perf.index]
        st.dataframe(perf, use_container_width=True, height=252)
        st.caption("Performance values are shown in the application's display units. Edit them under Decision Matrix.")
    with right:
        st.markdown('<div class="panel-title">AHP Pairwise Comparison Matrix</div>', unsafe_allow_html=True)
        labels = [c["id"] for c in core.CRITERIA]
        matrix = pd.DataFrame(inp["A"], index=labels, columns=labels)
        st.dataframe(matrix.style.format("{:.2f}"), use_container_width=True, height=252)
        st.caption("Reciprocal judgments are generated from the current Saaty comparisons.")

    st.markdown('<div class="section-heading"><span>02</span> Analysis overview</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 1.05, 1.35])
    with c1:
        st.markdown('<div class="panel-title">AHP Criteria Weights</div>', unsafe_allow_html=True)
        weights = pd.DataFrame({"Criterion": core.CRIT_SHORT, "Weight": ahp["weights"]})
        st.dataframe(weights.style.format({"Weight": "{:.3f}"}), use_container_width=True, hide_index=True, height=220)
        st.metric("Consistency Ratio (CR)", f"{ahp['CR']:.4f}", "Acceptable" if ahp["acceptable"] else "Needs review")
    with c2:
        st.markdown('<div class="panel-title">TOPSIS Ranking</div>', unsafe_allow_html=True)
        ranking = res["ranking"].copy()
        out = pd.DataFrame({"Alternative": [f"{i} · {core.ALT_NAMES[i]}" for i in ranking.index],
                            "Closeness": ranking["CC"].values, "Rank": ranking["Rank"].values})
        st.dataframe(out.style.format({"Closeness": "{:.3f}"}), use_container_width=True, hide_index=True, height=220)
    with c3:
        st.markdown('<div class="panel-title">Key Visualizations</div>', unsafe_allow_html=True)
        st.plotly_chart(charts.weights_donut(ahp["weights"]), use_container_width=True, key="dashboard_weights")
        st.plotly_chart(charts.cc_bar(res), use_container_width=True, key="dashboard_ranking")

    st.markdown('<div class="section-heading"><span>03</span> Final recommendation</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="recommendation"><div class="recommendation-icon">🏆</div><div>'
        f'<div class="recommendation-label">{ "UPDATED RECOMMENDATION" if changed else "BASELINE RECOMMENDATION" }</div>'
        f'<div class="recommendation-title">{rec["best"]} — {rec["name"]}</div>'
        f'<div class="recommendation-copy">{rec["summary"]}</div></div>'
        f'<div class="recommendation-score"><strong>{rec["cc"]:.3f}</strong><span>Closeness coefficient</span></div></div>',
        unsafe_allow_html=True,
    )
    if not ahp["acceptable"]:
        st.warning("The AHP consistency ratio is above the accepted threshold. Treat this recommendation as provisional.")
    st.caption("Project data are literature-informed estimates and team assumptions for a hypothetical corridor, not live traffic measurements.")


if page == "Dashboard":
    dashboard()
elif page == "Problem & Alternatives":
    tab_problem.render()
elif page == "Decision Matrix":
    tab_input.render()
elif page == "AHP & TOPSIS Analysis":
    tab_techniques.render(inp)
elif page == "Results & Recommendation":
    tab_results.render(inp)
