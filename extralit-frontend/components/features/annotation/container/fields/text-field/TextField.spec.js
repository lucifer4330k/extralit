import { shallowMount, createLocalVue } from "@vue/test-utils";
import TextField from "./TextField.vue";

const localVue = createLocalVue();

// Mock useTextFieldViewModel since we are only interested in rendering logic
jest.mock("./useTextFieldViewModel", () => ({
  useTextFieldViewModel: () => {}
}));

describe("TextField.vue Security", () => {
  const mountComponent = (propsData) => {
    return shallowMount(TextField, {
      localVue,
      propsData: {
        id: "test-id",
        title: "Test Title",
        searchText: "",
        useMarkdown: false,
        useTable: false,
        fieldText: "Default Text", // Provide a default value
        ...propsData
      },
      mocks: {
        $t: (msg) => msg,
        $language: {
          isRTL: () => false
        },
        $copyToClipboard: jest.fn()
      },
      stubs: {
        BaseActionTooltip: true,
        BaseButton: true,
        svgicon: true,
        RenderTable: true,
        MarkdownRenderer: true,
        Sandbox: true
      }
    });
  };

  it("sanitizes HTML when fieldText does not match isHTML regex but contains HTML tags", () => {
    const maliciousPayload = '<img src=x onerror=alert(1)>';
    const wrapper = mountComponent({ fieldText: maliciousPayload });

    // The payload should be sanitized. DOMPurify removes the img tag entirely if src is invalid?
    // Or just removes onerror.
    // DOMPurify default behavior: removes event handlers.
    // So <img src=x onerror=alert(1)> becomes <img src="x">.

    expect(wrapper.html()).not.toContain('onerror=');
    expect(wrapper.html()).toContain('<img src="x">');

    const contentDiv = wrapper.find('.content-area > div:not(.content-area)');
    expect(contentDiv.exists()).toBe(true);
    expect(contentDiv.element.innerHTML).toBe('<img src="x">');
  });

  it("injects highlight styles on mount", () => {
    const wrapper = mountComponent({ id: "style-test" });
    const styleId = "highlight-style-style-test";
    const styleElement = document.getElementById(styleId);
    expect(styleElement).toBeTruthy();
    expect(styleElement.textContent).toContain("::highlight(search-text-highlight-style-test)");

    wrapper.destroy();
    expect(document.getElementById(styleId)).toBeNull();
  });
});
