import json
import re
import jsonpath
import allure
from common.readyaml import ReadYamlDate, get_testcase_yaml
from common.debugtalk import DebugTalk
from conf.operationConfig import OperationConfig
from common.sendRequests import SendRequests
from common.recordlog import logs
from common.assertions import Assertions

assert_res = Assertions()


class RequestsBase:

    def __init__(self):
        self.read = ReadYamlDate()
        self.conf = OperationConfig()
        self.send = SendRequests()

    def replace_load(self, data):  # 热加载
        '''
        yaml文件替换解析有${}格式的数据
        :return:
        '''
        str_data = data
        if not isinstance(data, str):
            str_data = json.dumps(data, ensure_ascii=False)

        for i in range(str_data.count('${')):

            if "${" in str_data and "}" in str_data:
                # index检测字符串是否子字符串，并找到字符串的索引位置
                strat_index = str_data.index('$')
                end_index = str_data.index('}', strat_index)
                ref_all_params = str_data[strat_index:end_index + 1]
                # print(ref_all_params)
                # 取出函数名
                func_name = ref_all_params[2:ref_all_params.index('(')]
                # 取出函数里面的参数值
                funcs_params = ref_all_params[ref_all_params.index('(') + 1:ref_all_params.index(')')]
                # 传入替换的参数获取对应的值
                # extract_data = getattr(DebugTalk(),func_name)(*funcs_params.split(',') if funcs_params else "")
                extract_data = getattr(DebugTalk(), func_name)(
                    *[int(p.strip()) if p.strip().isdigit() else p.strip() for p in funcs_params.split(',') if
                      p.strip()] if funcs_params else ())
                str_data = str_data.replace(ref_all_params, str(extract_data))

        # 还原数据
        if data and isinstance(data, dict):  # 若data是字典，做上面的操作
            data = json.loads(str_data)
        else:
            data = str_data

        return data

    def specification_yaml(self, case_info):
        '''
        规范yaml接口测试数据的写法
        :param case_info: list类型，调试case_info[0]
        :return:
        '''
        params_type = ['params', 'data', 'json']
        try:
            base_url = self.conf.get_envi('host')
            url = base_url + case_info['baseInfo']['url']
            allure.attach(url, f'接口地址：{url}')
            api_name = case_info['baseInfo']['api_name']
            allure.attach(url, f'接口名称：{api_name}')
            method = case_info['baseInfo']['method']
            allure.attach(url, f'请求方法：{method}')
            header = case_info['baseInfo']['header'].copy()  # 深拷贝避免污染原数据
            allure.attach(str(header), f'原始请求头：{header}', allure.attachment_type.TEXT)

            # ============ Cookie处理逻辑（核心：新增跳过判断） ============
            cookie = None
            # 1. 判断用例是否配置了cookies字段（不存在/为空则跳过）
            cookie_raw = case_info['baseInfo'].get('cookies')
            if cookie_raw and cookie_raw.strip():  # 仅当cookies字段存在且非空时处理
                try:
                    # 解析模板（提取嵌套的access_token_cookie值）
                    cookie_value = self.replace_load(cookie_raw)
                    logs.info(f"从提取器获取的Cookie值：{cookie_value}")


                    # 按接口要求格式组装Cookie（access_token_cookie=值）
                    cookie_key = "access_token_cookie"
                    cookie_str = f"{cookie_key}={cookie_value.strip()}"
                    header['Cookie'] = cookie_str
                    logs.info(f"最终Cookie请求头：{cookie_str}")
                    allure.attach(cookie_str, f'最终Cookie：{cookie_str}', allure.attachment_type.TEXT)

                except Exception as e:
                    logs.error(f"Cookie处理失败：{str(e)}", exc_info=True)
                    raise e
            else:
                # 无Cookie配置时跳过，打印日志说明
                logs.info("用例未配置cookies字段，跳过Cookie处理")
                allure.attach("无", f'Cookie配置：无', allure.attachment_type.TEXT)

            # ============ 执行测试用例 ============
            for tc in case_info['testCase']:
                case_name = tc.pop('case_name')
                allure.attach(case_name, f'测试用例名称：{case_name}', allure.attachment_type.TEXT)
                validation = tc.pop('validation')
                extract = tc.pop('extract', None)
                extract_list = tc.pop('extract_list', None)

                # 替换请求参数中的模板变量
                for key, value in tc.items():
                    if key in params_type:
                        tc[key] = self.replace_load(value)

                logs.info(f"最终请求参数：{tc}")
                logs.info(f"最终请求头：{header}")

                # 发送请求（无Cookie时cookies传None，不影响）
                res = self.send.run_main(
                    name=api_name,
                    url=url,
                    case_name=case_name,
                    header=header,
                    method=method,
                    cookies=cookie,
                    file=None, **tc
                )

                # 处理响应
                res_text = res.text
                allure.attach(res_text, f'接口响应信息：{res_text}', allure.attachment_type.TEXT)
                allure.attach(str(res.status_code), f'接口状态码：{res.status_code}', allure.attachment_type.TEXT)

                # 解析响应JSON（兜底处理）
                try:
                    res_json = res.json()
                except Exception as e:
                    logs.error(f"响应JSON解析失败：{res_text}，异常：{e}")
                    res_json = {"msg": res_text}

                # 提取响应数据
                if extract is not None:
                    self.extract_data(extract, res_text)
                if extract_list is not None:
                    self.extract_data_list(extract_list, res_text)

                # 执行断言
                assert_res.assert_result(validation, res_json, res.status_code)

        except Exception as e:
            logs.error(f"接口测试执行失败：{str(e)}", exc_info=True)
            raise e

    def extract_data(self, testcase_extract, response):
        '''
        提取接口的返回值，支持正则表达式提取，以及json提取器
        :param testcase_extract: yaml文件中的extract值
        :param response: 接口的实际返回值
        :return:
        '''
        pattenr_list = ['(.+?)', '(.*?)', r'(\d+)', r'(\d*)']
        try:
            for key, value in testcase_extract.items():
                # 处理正则表达式的提取
                for pat in pattenr_list:
                    if pat in value:
                        ext_list = re.search(value, response)
                        if pat in [r'(\d+)', r'(\d*)']:
                            extract_data = {key: int(ext_list.group(1))}
                        else:
                            extract_data = {key: ext_list.group(1)}
                        logs.info(f'正则表达式提取到的参数：{extract_data}')
                        self.read.write_yaml_data(extract_data)
                # 处理json提取器
                if "$" in value:
                    ext_json = jsonpath.jsonpath(json.loads(response), value)[0]
                    if ext_json:
                        extract_data = {key: ext_json}
                    else:
                        extract_data = {key: '未提取到数据，该接口返回值为空，或者json提取表达式有误！'}
                    logs.info(f'json提取到的参数：{extract_data}')
                    self.read.write_yaml_data(extract_data)
        except:
            logs.error('接口返回值提取异常，请检查yaml文件的extract表达式是否正确！')

    def extract_data_list(self, testcase_extract_list, response):
        """
        提取多个参数，支持正则表达式和json提取，提取结果以列表形式返回
        :param testcase_extract_list: yaml文件中的extract_list信息
        :param response: 接口的实际返回值,str类型
        :return:
        """
        try:
            for key, value in testcase_extract_list.items():
                if "(.+?)" in value or "(.*?)" in value:
                    ext_list = re.findall(value, response, re.S)
                    if ext_list:
                        extract_date = {key: ext_list}
                        logs.info('正则提取到的参数：%s' % extract_date)
                        self.read.write_yaml_data(extract_date)
                if "$" in value:
                    # 增加提取判断，有些返回结果为空提取不到，给一个默认值
                    ext_json = jsonpath.jsonpath(json.loads(response), value)
                    if ext_json:
                        extract_date = {key: ext_json}
                    else:
                        extract_date = {key: "未提取到数据，该接口返回结果可能为空"}
                    logs.info('json提取到参数：%s' % extract_date)
                    self.read.write_yaml_data(extract_date)
        except:
            logs.error('接口返回值提取异常，请检查yaml文件extract_list表达式是否正确！')



