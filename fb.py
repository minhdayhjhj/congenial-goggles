
import customtkinter
import requests
import threading
from time import sleep
from datetime import datetime
import re

class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        self.title("Facebook Group Member Adder")
        self.geometry("700x550")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.sidebar_frame = customtkinter.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        self.logo_label = customtkinter.CTkLabel(self.sidebar_frame, text="Tool Control", font=customtkinter.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.cookie_entry = customtkinter.CTkEntry(self.sidebar_frame, placeholder_text="Enter Facebook Cookie")
        self.cookie_entry.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

        self.group_link_entry = customtkinter.CTkEntry(self.sidebar_frame, placeholder_text="Enter Group Link")
        self.group_link_entry.grid(row=2, column=0, padx=20, pady=10, sticky="ew")

        self.amount_entry = customtkinter.CTkEntry(self.sidebar_frame, placeholder_text="Amount to Add")
        self.amount_entry.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        self.delay_entry = customtkinter.CTkEntry(self.sidebar_frame, placeholder_text="Delay (seconds)")
        self.delay_entry.grid(row=4, column=0, padx=20, pady=10, sticky="ew")

        self.start_button = customtkinter.CTkButton(self.sidebar_frame, text="Start", command=self.start_buffering)
        self.start_button.grid(row=5, column=0, padx=20, pady=10)

        self.log_textbox = customtkinter.CTkTextbox(self, width=450)
        self.log_textbox.grid(row=0, column=1, padx=(20, 20), pady=(20, 20), sticky="nsew")
        self.log_textbox.configure(state="disabled")

    def log(self, message):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", message + "\n")
        self.log_textbox.configure(state="disabled")
        self.log_textbox.see("end")

    def start_buffering(self):
        cookie = self.cookie_entry.get()
        group_link = self.group_link_entry.get()
        amount = self.amount_entry.get()
        delay = self.delay_entry.get()

        if not all([cookie, group_link, amount, delay]):
            self.log("Please fill in all fields.")
            return

        try:
            amount = int(amount)
            delay = int(delay)
        except ValueError:
            self.log("Amount and Delay must be integers.")
            return

        threading.Thread(target=self.run_buffering_logic, args=(cookie, group_link, amount, delay)).start()

    def run_buffering_logic(self, cookie, group_link, amount, delay):
        self.log("Checking cookie...")
        try:
            headers = {
                'authority': 'mbasic.facebook.com',
                'cache-control': 'max-age=0',
                'sec-ch-ua': '"Google Chrome";v="93", " Not;A Brand";v="99", "Chromium";v="93"',
                'sec-ch-ua-mobile': '?0',
                'sec-ch-ua-platform': '"Windows"',
                'upgrade-insecure-requests': '1',
                'origin': 'https://mbasic.facebook.com',
                'content-type': 'application/x-www-form-urlencoded',
                'user-agent': 'Mozilla/5.0 (Windows NT 6.3; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/93.0.4577.82 Safari/537.36',
                'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
                'sec-fetch-site': 'same-origin',
                'sec-fetch-mode': 'navigate',
                'sec-fetch-user': '?1',
                'sec-fetch-dest': 'document',
                'referer': 'https://mbasic.facebook.com/',
                'accept-language': 'en-US,en;q=0.9',
                'cookie': cookie,
            }
            find_data = requests.get("https://mbasic.facebook.com/", headers=headers).text
            fb_dtsg = find_data.split('<input type="hidden" name="fb_dtsg" value="')[1].split('"')[0]
            jazoest = find_data.split('<input type="hidden" name="jazoest" value="')[1].split('"')[0]
            self.log("Cookie is live.")
        except Exception as e:
            self.log(f"Cookie is dead or invalid. Error: {e}")
            return

        self.log("Getting Page Pro5 list...")
        try:
            headers_getid = {'cookie': cookie}
            data = {
                'fb_dtsg': fb_dtsg,
                'jazoest': jazoest,
                'variables': '{"showUpdatedLaunchpointRedesign":true,"useAdminedPagesForActingAccount":false,"useNewPagesYouManage":true}',
                'doc_id': '5300338636681652'
            }
            getidpro5 = requests.post('https://www.facebook.com/api/graphql/', headers=headers_getid, data=data).json()['data']['viewer']['actor']['profile_switcher_eligible_profiles']['nodes']
            list_id_name_page = [f"{i['profile']['id']}|{i['profile']['name']}" for i in getidpro5]
            self.log(f"Successfully got {len(list_id_name_page)} Page Pro5.")
        except Exception as e:
            self.log(f"Failed to get Page Pro5 list. Error: {e}")
            return

        self.log("Getting group ID...")
        try:
            get_id_gr = requests.post('https://id.traodoisub.com/api.php', data={"link": group_link}).json()
            if 'success' in get_id_gr:
                id_gr = get_id_gr["id"]
                self.log(f"Group ID: {id_gr}")
            else:
                self.log("Invalid group link.")
                return
        except Exception as e:
            self.log(f"Failed to get group ID. Error: {e}")
            return

        self.log(f"Starting to add {amount} members with a delay of {delay} seconds...")
        for i in range(min(amount, len(list_id_name_page))):
            threading.Thread(target=self.add_member, args=(cookie, fb_dtsg, jazoest, id_gr, list_id_name_page[i], i)).start()
            sleep(delay)

    def add_member(self, cookie, fb_dtsg, jazoest, id_gr, page_data, index):
        time = datetime.now().strftime("%H:%M:%S")
        uid_page, name_page = page_data.split('|')
        
        headers = {
            'authority': 'www.facebook.com',
            'accept': '*/*',
            'accept-language': 'vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5',
            'origin': 'https://www.facebook.com',
            'referer': f'https://www.facebook.com/groups/{id_gr}',
            'sec-ch-prefers-color-scheme': 'light',
            'sec-ch-ua': '"Chromium";v="106", "Google Chrome";v="106", "Not;A=Brand";v="99"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/106.0.0.0 Safari/537.36',
            'viewport-width': '1221',
            'x-fb-friendly-name': 'GroupCometJoinForumMutation',
            'x-fb-lsd': '1CWQYotunk8BXwcjavghDO',
            'cookie': f'{cookie}i_user={uid_page};',
        }

        data = {
            'av': uid_page,
            '__user': uid_page,
            '__a': '1',
            '__dyn': '7AzHxqU5a5Q1ryaxG4VuC0BVU98nwgU765QdwSwMwNw9G2Saxa1NwJwpUe8hw6vwb-q7oc81xoswMwto88422y11xmfz83WwgEcHzoaEnxO0Bo7O2l2Utwwwi831wiEjwZwlo5qfK6E7e58jwGzEaE5e7oqBwJK2W5olwUwlu5pUfE2FBx_y8lz83VBwJCwLyES0Io88cA0z8c84qifxe3u362-2B0oobo8o',
            '__csr': 'gT3c9Tf4Ph3lndq9E8btWdIy8B6OFTAFqZuBpWIDkDYLF8HWhaKiB9qhqHB-yAFpRXyqWV4dWpaBiHZ7J9d4G5V8GmV9u9CgGK4oKVu4agtG5quFoy9zkeBGucHAmbGnKnyonykmErBg84ubyU6e4FGxa10zpo42axi1AwNzp8C13wIz98a8O6U9UiG2-48bU3fCK19wPwpoOdwKwsrwCw-wk85q1swu84C4E1gE0aJE09kE031nw2780oow8q0S8ANO06fg0F-05mE0m4y3Q0cnwtyw0r1oW0A81oE1981VE0-K0L82xw',
            '__req': 's',
            '__hs': '19323.HYP:comet_pkg.2.1.0.2.1',
            'dpr': '1',
            '__ccg': 'EXCELLENT',
            '__rev': '1006638605',
            '__s': 'g46m30:o2pr1z:3yzc8j',
            '__hsi': '7170501783158722778',
            '__comet_req': '15',
            'fb_dtsg': fb_dtsg,
            'jazoest': jazoest,
            'lsd': '1CWQYotunk8BXwcjavghDO',
            '__aaid': '497084035286445',
            '__spin_r': '1006638605',
            '__spin_b': 'trunk',
            '__spin_t': '1669512545',
            'fb_api_caller_class': 'RelayModern',
            'fb_api_req_friendly_name': 'GroupCometJoinForumMutation',
            'variables': f'{{"feedType":"DISCUSSION","groupID":"{id_gr}","imageMediaType":"image/x-auto","input":{{"action_source":"GROUP_MALL","attribution_id_v2":"CometGroupDiscussionRoot.react,comet.group,via_cold_start,1669512546874,734244,2361831622,","group_id":"{id_gr}","group_share_tracking_params":{{"app_id":"2220391788200892","exp_id":"null","is_from_share":false}},"actor_id":"{uid_page}","client_mutation_id":"1"}},"inviteShortLinkKey":null,"isChainingRecommendationUnit":false,"isEntityMenu":true,"scale":1,"source":"GROUP_MALL","renderLocation":"group_mall","__relay_internal__pv__GroupsCometEntityMenuEmbeddedrelayprovider":true,"__relay_internal__pv__GlobalPanelEnabledrelayprovider":true}}',
            'server_timestamps': 'true',
            'doc_id': '5608919199222447',
            'fb_api_analytics_tags': '["qpl_active_flow_ids=431626709"]',
        }
        try:
            response = requests.post('https://www.facebook.com/api/graphql/', headers=headers, data=data)
            response.raise_for_status()
            self.log(f"[{index+1}] | {time} | SUCCESS | {uid_page} | {name_page} | {id_gr}")
        except requests.exceptions.RequestException as e:
            self.log(f"[{index+1}] | {time} | FAILED | {uid_page} | {name_page} | {id_gr} | Error: {e}")

if __name__ == "__main__":
    app = App()
    app.mainloop()