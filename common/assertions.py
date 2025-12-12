import operator
import os.path
import allure
import jsonpath

from common.recordlog import logs
from common.connection import ConnectMysql

class Assertions:
    '''
    接口断言模式封装，支持：
    1、字符串包含
    2、结果相等断言
    3、结果不相等断言
    4、断言接口返回值里面的任意一个值
    5、数据库断言
    '''

    import jsonpath
    import allure
    import logging

    logs = logging.getLogger(__name__)

    def contains_assert(self, value, response, status_code):
        '''
        第一种模式，字符串包含断言，断言预期结果的字符串是否包含在接口的实际返回结果当中
        :param value: 预期结果，yaml文件当中validation下的结果
        :param response:
        :param status_code:
        :return:
        '''
        # 断言状态标识：0代表成功，其他代表失败
        flag = 0
        for assert_key, assert_value in value.items():
            print(assert_key, assert_value)
            if assert_key == 'status_code':
                # 仅简单转整数（不额外加try，若类型错自然报错，符合极简要求）
                if int(assert_value) != int(status_code):
                    flag += 1
                    allure.attach(f'预期结果：{assert_value}\n实际结果为：{status_code}，响应代码断言结果：失败',
                                  allure.attachment_type.TEXT)
                    logs.error('contains断言失败，接口返回码【%s】不等于【%s】' % (status_code, assert_value))
            else:
                resp_list = jsonpath.jsonpath(response, '$..%s' % assert_key)
                # 仅加一行判定：避免resp_list为False/空列表时下标报错
                if resp_list and resp_list is not False:
                    # 不覆盖resp_list，改用新变量存拼接结果（避免日志取错值）
                    resp_str = resp_list[0] if not isinstance(resp_list[0], str) else ''.join(resp_list)
                    # 简单转字符串处理None（仅一行）
                    if str(assert_value) in str(resp_str):
                        logs.info('字符串包含断言成功，预期结果为【%s】，实际结果为：【%s】' % (assert_value, resp_list[0]))
                    else:
                        flag += 1
                        logs.error('响应文本断言失败，预期结果为【%s】，实际结果为：【%s】' % (assert_value, resp_list[0]))
                else:
                    flag += 1  # 无匹配值时直接标记失败
        return flag

    def equal_assert(self, value, response):
        '''
        相等断言模式
        :param value: 预期结果，也就是yaml文件里validation关键字下的参数，必须为dict类型
        :param response: 接口的实际返回结果
        :return: flag标识，0表示测试通过，非0表示测试不通过
        '''
        flag = 0
        res_list = []
        if isinstance(value, dict) and isinstance(response, dict):
            # 处理实际结果的数据结构，保持与预期结果的数据结构一致
            for res in response:
                if list(value.keys())[0] != res:
                    res_list.append(res)
            for rl in res_list:
                del response[rl]

            # 通过判断实际结果的字典和预期结果的字典
            eq_assert = operator.eq(response, value)
            if eq_assert:
                logs.info(f'相等断言成功，接口的实际结果为：{response}，等于预期结果：{str(value)}')
            else:
                flag = flag + 1
                logs.error(f'相等断言失败，接口的实际结果为：{str(value)}，不等于接口实际返回值：{response}')
        else:
            raise TypeError('相等断言失败——类型错误，预期结果和接口的实际响应结果必须为字典类型！')
        return flag

    def not_equal_assert(self, value, response):
        '''
            相等断言模式
            :param value: 预期结果，也就是yaml文件里validation关键字下的参数，必须为dict类型
            :param response: 接口的实际返回结果
            :return: flag标识，0表示测试通过，非0表示测试不通过
            '''
        flag = 0
        res_list = []
        if isinstance(value, dict) and isinstance(response, dict):
            # 处理实际结果的数据结构，保持与预期结果的数据结构一致
            for res in response:
                if list(value.keys())[0] != res:
                    res_list.append(res)
            for rl in res_list:
                del response[rl]

            # 通过判断实际结果的字典和预期结果的字典
            eq_assert = operator.ne(self,response, value)
            if eq_assert:
                logs.info(f'不相等断言成功，接口的实际结果为：{response}，不等于预期结果：{str(value)}')
            else:
                flag = flag + 1
                logs.error(f'不相等断言失败，接口的实际结果为：{str(value)}，等于接口实际返回值：{response}')
        else:
            raise TypeError('相等断言失败——类型错误，预期结果和接口的实际响应结果必须为字典类型！')
        return flag

    def assert_mysql(self,expected_sql):
        '''
        数据库断言模式
        :param expected_sql: 预期结果，也就是yaml文件的SQL语句
        :return: 返回flag标识，0表示测试通过，非0表示测试失败
        '''
        flag = 0
        conn = ConnectMysql()
        db_value = conn.query(expected_sql)
        if db_value is not None:
            logs.info('数据库断言成功')
        else:
            flag = flag + 1
            logs.error('数据库断言失败，请检查数据库是否存在该数据')
        return flag


    def assert_result(self, expected, response, status_code):
        '''
        断言模式，通过all_flag标记
        :param expected: 预期结果
        :param response: 接口实际返回结果，需要json格式
        :param status_code: 接口实际返回状态码
        :return:
        '''
        all_flag = 0  # 累加失败数：0=全部成功，>0=存在失败
        try:
            for yq in expected:
                for key, value in yq.items():
                    current_fail = 0  # 当前断言是否失败：0=成功，1=失败
                    if key == 'contains':
                        # contains_assert返回0=成功，1=失败
                        current_fail = self.contains_assert(value, response, status_code)
                    elif key == 'eq':
                        # equal_assert返回0=成功，1=失败
                        current_fail = self.equal_assert(value, response)
                    elif key == 'ne':
                        current_fail = self.equal_assert(value, response)
                    elif key == 'db':
                        self.assert_mysql(value)
                        current_fail = self.equal_assert(value, response)
                    else:
                        logs.warning(f"未识别的断言类型：{key}，按失败处理")
                        current_fail = 1  # 未识别类型记为失败

                    all_flag += current_fail  # 累加失败数

            # 若存在失败，主动触发断言异常（移除数量总结）
            if all_flag > 0:
                raise AssertionError("断言失败")

            logs.info('测试成功！')

        except AssertionError as ae:
            logs.error('测试失败！')
            logs.error(f'异常信息：{ae}')
            raise  # 向上抛出断言异常，供测试框架捕获
        except Exception as e:
            logs.error('测试失败！')
            logs.error(f'异常信息：执行错误 - {e}')
            raise  # 向上抛出其他执行错误


