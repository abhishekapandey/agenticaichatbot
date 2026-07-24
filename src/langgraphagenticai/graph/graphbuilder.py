from langgraph.graph import StateGraph, START, END
from src.langgraphagenticai.state.state import State
from src.langgraphagenticai.nodes.basic_chatbot_node import BasicChatbotNode
from src.langgraphagenticai.nodes.chatbot_with_tool_node import ChatbotWithToolNode
from src.langgraphagenticai.tools.search_tool import *
from langgraph.prebuilt import tools_condition, ToolNode


class GraphBuilder:
    def __init__(self, model):
        self.llm = model
        self.graph_builder = StateGraph(State)

    def basic_chatbot_build_graph(self):
        """
        Builds a basic chatbot graph using LangGraph,
        This method initializes a chatbot node using the "BasicChatbotNode" class and integrates it into the graph.
        The chatbot node is set as both the entry and exit point of the graph.
        """
        self.basic_chatbot_node = BasicChatbotNode(self.llm)
        self.graph_builder.add_node("chatbot",self.basic_chatbot_node.process)
        #print(f"Process: {self.basic_chatbot_node.process}")
        self.graph_builder.add_edge(START,"chatbot")
        self.graph_builder.add_edge("chatbot",END)
        print(f"Basic Chatbot Loaded")

    def chatbot_with_tools_build_graph(self):
        """
        Builds an advance chatbot graph with tool integrations using LangGraph,
        This method initializes a chatbot node with tool capabilities using the "BasicChatbotNode" class and integrates it into the graph.
        The chatbot node is set as both the entry and exit point of the graph.
        """
        ## Define the tool and tool node
        tools = get_tools()
        tool_node = create_tool_node(tools)

        ## Define the LLM
        llm = self.llm

        ## Defne the chatbot node
        obj_chatbot_with_tool_node = ChatbotWithToolNode(llm)
        chatbot_node = obj_chatbot_with_tool_node.create_chatbot(tools)

        ## Add nodes
        self.graph_builder.add_node("chatbot",chatbot_node)
        self.graph_builder.add_node("tools",tool_node)
        #print(f"Process: {self.basic_chatbot_node.process}")
        self.graph_builder.add_edge(START,"chatbot")
        self.graph_builder.add_conditional_edges("chatbot",tools_condition)
        self.graph_builder.add_edge("tools","chatbot")
        self.graph_builder.add_edge("chatbot",END)
        print(f"Chatbot with Tools Loaded")

        

    def setup_graph(self, usecase: str):
        """
        Sets up the graph for the selected use case.
        """
        
        if usecase== "Basic Chatbot":
            self.basic_chatbot_build_graph()
            compiled_graph = self.graph_builder.compile()

        if usecase== "Chatbot with Web":
            self.chatbot_with_tools_build_graph()
            compiled_graph = self.graph_builder.compile()
            
            

        return compiled_graph
