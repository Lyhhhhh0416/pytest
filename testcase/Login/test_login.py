import pytest
import allure
from common.readyaml import get_testcase_yaml
from common.sendRequests import SendRequests
from common.recordlog import logs
from base.apiutil import RequestsBase

@allure.feature('登录接口')
class TestLogin:

    #@pytest.mark.skip
    @pytest.mark.run(order=1)
    @allure.story('用户名和密码登录正常校验')
    @pytest.mark.parametrize('params', get_testcase_yaml('./testcase/Login/login.yaml'))
    def test_case01(self, params):
        RequestsBase().specification_yaml(params)


